"""Post-generation check: a claim attributed to a named paper must be supported by that paper's abstract (fix 4, stage b).

One short model call reads the script and the abstracts of the papers it names, finds every sentence that attributes a claim to
one of them (by name, or by pointing back: "that paper", "the authors", "their work") and judges each against the abstract of that
paper only. The model returns quotes and verdicts; the code accepts a verdict only if the quoted sentence really occurs in the
script and the paper is one of the papers it was given. An unsupported attribution is a reason to regenerate (the sentence is quoted
back); after the allowed regenerations the episode fails. The check fails closed: if it cannot run, the episode is not accepted.
There is no rewriting pass.

Nothing here knows about Firestore, audio or publishing. ``llm_call`` is injected so tests run offline.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Sequence

from json_reply import StructuredReplyError, check_object, parse_json_reply

ATTRIBUTION_FIELDS = {"quote": str, "pid": str, "verdict": str, "reason": str}   # as the prompt asks; a reason may be empty

LlmCall = Callable[[str, str], Awaitable[str]]  # (system, user) -> JSON text

PROMPT_ID = "ATTRIBUTIONS@1"
MAX_ABSTRACT_CHARS = 2500
SYSTEM = ("You check whether a podcast script's claims about named papers are supported by those papers' abstracts. "
          "You return JSON only. You judge only against the abstract text you are given, never against what you know.")
INSTRUCTIONS = (
    "Below are PAPERS (each with an id and its abstract) and a SCRIPT.\n"
    "Find every sentence in the SCRIPT that attributes a claim, finding, method, argument, position or conclusion to one of the PAPERS "
    "or to its authors. That includes sentences that name the paper or authors (\"Smith and Lee show that ...\", \"according to ...\", "
    "\"the paper highlights ...\") and sentences that point back to a paper just discussed (\"that paper explicitly says ...\", \"the "
    "authors argue ...\", \"their work demonstrates ...\", \"it positions ...\"). Do not include sentences that only name a paper "
    "without saying what it claims, and do not include the speakers' own opinions that are not attributed to a paper.\n"
    "For each such sentence give: quote (the attributing sentence, copied verbatim from the SCRIPT, at most 300 characters), pid (the "
    "paper id it is attributed to), verdict, reason.\n"
    "verdict is \"supported\" if the abstract states what the sentence attributes to the paper, or clearly implies it as a plain "
    "paraphrase. verdict is \"unsupported\" if the abstract does not say it, contradicts it, or if the sentence attributes to the paper "
    "stronger certainty, novelty, significance or scope than the abstract claims (for example \"explicitly\", \"fundamentally "
    "challenges\", \"proves\", \"redefines\", \"for all\") that the abstract does not. Judge only the abstract. The reason is one short "
    "sentence.\n"
    "Return JSON: {\"attributions\": [{\"quote\": \"...\", \"pid\": \"P1\", \"verdict\": \"supported\", \"reason\": \"...\"}]}. "
    "Return {\"attributions\": []} if there are none. Never put a backslash or LaTeX command in the JSON; write notation as plain words."
)


class AttributionCheckUnavailable(Exception):
    """The check could not run (model error or unparseable answer). The episode must not be accepted unchecked."""

    def __init__(self, message: str, raw: str = ""):
        self.raw = (raw or "")[:300]
        super().__init__(message)


class AttributionError(Exception):
    """Raised when the script still attributes claims its cited papers' abstracts do not support after the allowed regenerations."""

    def __init__(self, violations: List[Dict[str, Any]]):
        self.violations = violations
        super().__init__("The generated script attributes " + str(len(violations)) + " claim(s) to papers whose abstracts do not support them, "
                         "and regeneration did not remove them, so no episode was published: " +
                         "; ".join(f'"{v["quote"][:90]}"' for v in violations[:4]) + ("; ..." if len(violations) > 4 else ""))


@dataclass
class AttributionResult:
    checked: List[Dict[str, Any]] = field(default_factory=list)      # every attribution the model reported and the code accepted
    violations: List[Dict[str, Any]] = field(default_factory=list)   # the unsupported ones
    skipped_reason: str = ""                                          # set when there was nothing to check
    not_counted: int = 0                                              # well-formed entries the code did not count (quote not in the script, or a paper not given)

    @property
    def passed(self) -> bool:
        return not self.violations

    def summary(self) -> Dict[str, Any]:
        return {"passed": self.passed, "attributions": len(self.checked), "unsupported": len(self.violations), "skipped": self.skipped_reason,
                "not_counted": self.not_counted,
                "unsupported_quotes": [v["quote"] for v in self.violations]}


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip().lower()


def _in_script(quote: str, flat_script: str) -> bool:
    q = _flat(quote)
    return len(q) >= 12 and q[:80] in flat_script


def _label(paper: Any) -> str:
    first = (paper.authors[0] if paper.authors else "").split()
    who = (first[-1] if first else "the authors") + (" and colleagues" if len(paper.authors) > 2 else "")
    return f"{who} ({paper.year})" if paper.year else who


MAX_SOURCE_TEXT_CHARS = 60000      # one source's whole text in source-text mode: a guard against a runaway input, not a cut of any real passage
PROMPT_ID_SOURCE_TEXT = "ATTRIBUTIONS-SOURCE-TEXT@1"
SYSTEM_SOURCE_TEXT = SYSTEM.replace("abstracts", "source texts").replace("abstract text", "source text")
INSTRUCTIONS_SOURCE_TEXT = (INSTRUCTIONS.replace("its abstract", "its source text").replace("the abstract", "the source text")
                            .replace("The abstract", "The source text") + "\nA source text may be an abstract followed by a passage the "
                            "producer transcribed from the paper; \"[...]\" marks text left out. Judge against all of it.")


def parse_attributions(raw: str) -> list:
    """The "attributions" list of a reply, strictly (json_reply, #274): malformed, cut-off or incomplete output raises
    AttributionCheckUnavailable, never repaired."""
    try:
        items = parse_json_reply(raw, caller="attribution check", required={"attributions": list})["attributions"]
        for n, it in enumerate(items, 1):   # every entry, typed; one malformed entry fails the whole answer (Codex review 6301428832)
            check_object(it, f"attribution check: entry {n}", ATTRIBUTION_FIELDS, empty_ok=("reason",))
            if it["verdict"].strip().lower() not in ("supported", "unsupported"):
                raise StructuredReplyError(f"attribution check: entry {n}: the verdict is not supported or unsupported")
        return items
    except ValueError as e:
        raise AttributionCheckUnavailable(f"attribution check returned an unparseable answer: {e}", raw)


async def check_attributions(script: str, named_papers: Sequence[Any], llm_call: LlmCall, source_text: bool = False) -> AttributionResult:
    """`named_papers`: the confirmed papers the script names (each with pid, title, authors, year, abstract). Raises
    AttributionCheckUnavailable if the model step fails.

    `source_text` (curated mode): a paper's `abstract` holds its whole source text - the registry abstract and any passage transcribed from
    it - and the judge is given all of it, labelled as the source's text. The ordinary mode keeps the 2,500-character abstract. In curated
    mode the cut used to apply too, so a claim from late in a passage was judged unsupported against text the judge never saw
    (check-script, 2026-11-25)."""
    papers = [p for p in named_papers if (getattr(p, "abstract", "") or "").strip()]
    result = AttributionResult()
    if not papers or not (script or "").strip():
        result.skipped_reason = "no named papers with abstracts" if not papers else "empty script"
        return result
    cap, label = (MAX_SOURCE_TEXT_CHARS, "SOURCE TEXT") if source_text else (MAX_ABSTRACT_CHARS, "ABSTRACT")
    system, instructions = (SYSTEM_SOURCE_TEXT, INSTRUCTIONS_SOURCE_TEXT) if source_text else (SYSTEM, INSTRUCTIONS)
    block = "\n\n".join(f"[{p.pid}] {', '.join(p.authors[:3])} ({p.year}). {p.title}\n{label}: {p.abstract.strip()[:cap]}" for p in papers)
    user = f"{instructions}\n\nPAPERS:\n{block}\n\nSCRIPT:\n{script}"
    try:
        raw = await llm_call(system, user)
    except Exception as e:
        raise AttributionCheckUnavailable(f"attribution check failed: {type(e).__name__}: {e}")
    items = parse_attributions(raw)
    by_pid = {p.pid: p for p in papers}
    flat_script = _flat(script)
    for it in items:
        quote, pid = it["quote"].strip(), it["pid"].strip()
        verdict = it["verdict"].strip().lower()
        # the model reports; the code decides what counts: a real quote from the script, about a paper it was given. A well-formed entry
        # that fails this is not counted, and the count is kept (result.not_counted) so it is visible in the summary.
        if pid not in by_pid or not _in_script(quote, flat_script):
            result.not_counted += 1
            continue
        paper = by_pid[pid]
        rec = {"quote": quote[:600], "pid": pid, "label": _label(paper), "verdict": verdict, "reason": it["reason"][:300],
               "title": paper.title, "authors": list(paper.authors)[:6], "year": paper.year, "abstract": (paper.abstract or "").strip()[:MAX_ABSTRACT_CHARS]}
        result.checked.append(rec)
        if verdict == "unsupported":
            result.violations.append(rec)
    return result


def attribution_feedback(result: AttributionResult) -> str:
    """Instructions for the next attempt: each unsupported sentence quoted back with the paper it was pinned on."""
    lines = [f'"{v["quote"]}" (attributed to {v["label"]}; {v["reason"] or "the abstract does not say this"})' for v in result.violations[:8]]
    return ("\n\n**YOUR PREVIOUS SCRIPT WAS REJECTED because it attributes claims to papers whose abstracts do not support them:**\n- "
            + "\n- ".join(lines) +
            "\n\nAttribute to a paper only what its abstract states. Remove each unsupported claim, or state it as general background without "
            "naming the paper as its source. Do not add emphasis the paper does not claim (\"explicitly\", \"fundamentally\", \"proves\").\n")
