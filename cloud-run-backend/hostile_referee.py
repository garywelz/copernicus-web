"""The hostile referee: a last read of the final script by roster B's non-Anthropic judges, looking for what a hostile referee would object to.

Roster B is the October 2026 evaluation's stronger roster (copernicus-eval/evallib.py, ROSTERS["B"]; governance/ARCHITECTURE_REVIEW_2026-10-01/
phase2_gap3_verification_proposal.md): judges gpt-5.4-mini-2026-03-17 (OpenAI), claude-sonnet-5-5 (Anthropic) and gemini-3.8-flash (Google), with
gpt-5-mini-2025-08-07 as triage. Gary's rule (2026-11-29): the referee uses only roster B's non-Anthropic members, because so many of these episodes
concern Anthropic's and Claude's own results. So it is the two non-Anthropic JUDGES; the triage model is a filter, not a judge, and is not used.

What it does. Each judge reads the listed sources (each with its class and its status line) and the final script, and returns objections:
sentences quoted exactly, each with a kind and a reason. An objection whose sentence is not in the script is dropped (and counted). Objections are
grouped by sentence. A sentence BOTH judges object to is an AGREED objection, and an agreed objection HOLDS the episode: it is not voiced, and the
objection goes to Gary in the review packet. Every other objection goes to the packet as a high-risk sentence. The October data are why agreement
is the bar: roster B's models agreed on planted errors far more often than roster A's (governance/BULLETIN.md, 2026-10 gap 3 entries).

Nothing is repaired here and nothing here decides what is true. The calls are injectable, so this is tested offline.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Optional, Sequence

import curated_sources as cs

ROSTER_B = {"openai": "gpt-5.4-mini-2026-03-17", "anthropic": "claude-sonnet-5-5", "google": "gemini-3.8-flash",
            "triage": "gpt-5-mini-2025-08-07"}
REFEREE_MEMBERS = (("openai", ROSTER_B["openai"]), ("google", ROSTER_B["google"]))     # non-Anthropic judges only
HOLD_ON_AGREEMENT = True
# Every judge must give a valid read (#274, Codex review 6301428832): fewer valid reads than this holds the episode. A failed or malformed read
# is recorded in `errors` and never counts as a read, so it can never be taken for "no objections".
MIN_VALID_READS = len(REFEREE_MEMBERS)
# The fields of one objection, as the prompt asks for them; each must be there, a non-empty string (kind one of KINDS)
OBJECTION_FIELDS = {"sentence": str, "kind": str, "reason": str, "source": str}
MAX_SOURCE_CHARS = 24_000            # per source; a statement or passage longer than this is cut, and the prompt says so
MAX_OUTPUT_TOKENS = 4096             # the OpenAI judge's limit (unchanged)
# The Gemini judge thinks at "medium", not the pinned "low" every other Gemini call uses (Gary, 2026-12-11, #274). At "low" it almost stopped
# objecting (biology: 0 objections from 6 output tokens, twice); at "medium" it gave 2-3 per read but used up to ~16,000 output tokens
# on a maths script, so its limit is 32768: at 16384 a long read would stop at MAX_TOKENS, which is a failed read and holds the episode.
REFEREE_GEMINI_THINKING_LEVEL = "medium"
REFEREE_GEMINI_MAX_OUTPUT_TOKENS = 32768
KINDS = ("claim_beyond_sources", "misattribution", "status_overstated", "number_wrong", "unsourced_history", "ai_claim_beyond_source",
         "quote_not_in_source", "verification_upgraded", "other")

SYSTEM = (
    "You are a hostile referee for a science podcast that may say only what its listed sources state. You are given the sources, each with "
    "its class and the exact status line the episode must use for it, and the episode's script. Find every sentence a hostile, expert "
    "referee would object to. Object when a sentence: claims more than its source states (claim_beyond_sources); credits a claim to the wrong "
    "source or person (misattribution); makes a result sound more established than its status line allows, for example calling a preprint, a "
    "company release or a public statement proved, verified, certified, accepted or correct (status_overstated); gives a number the sources "
    "do not give (number_wrong); states history, consensus or a verdict no source states (unsourced_history); says more about what an AI "
    "system did - who posed the problem, who found or verified the result, whether it is formalized or refereed - than the source that "
    "reports it says (ai_claim_beyond_source); puts words in quotation marks that the source does not contain (quote_not_in_source); or "
    "treats a verification record as if it upgraded the claim it checked, when a record reports a check and is not a review of a written proof "
    "and not peer review (verification_upgraded). Use 'other' for anything else a referee would reject. Do not object to style, length, tone, "
    "or to a status line that is used word for word. Quote each sentence EXACTLY as it appears in the script. Answer with JSON only: "
    '{"objections": [{"sentence": "...", "kind": "...", "reason": "...", "source": "P1 or none"}]}. If there is nothing to object to, '
    'answer {"objections": []}.')

LlmCall = Callable[[str, str], Awaitable[str]]


class RefereeHold(Exception):
    """The referee held the episode before any audio was made: an objection both judges raised, or a judge that could not read the script."""

    def __init__(self, result: "RefereeResult"):
        self.result = result
        why = (f"{len(result.agreed)} objection(s) both judges raised" if result.agreed else "") + \
              ("; " if result.agreed and result.errors else "") + (f"no answer from {', '.join(result.errors)}" if result.errors else "")
        super().__init__(f"The episode is held for review before voicing ({why}). Nothing was voiced; the objections are on the job.")


def prompt(run, script: str) -> str:
    import status_sentences
    parts = ["SOURCES:"]
    for i in run.items:
        pid = run.pids[i["item_id"]]
        st = run.status_of(i)
        line = status_sentences.sentence_for(i, st) or "(peer reviewed: no status line)"
        text = run.source_texts().get(i["item_id"], "")
        cut = len(text) > MAX_SOURCE_CHARS
        parts.append(f"<<<[{pid}] class: {i['class'].replace('_', ' ')} | title: {i.get('title') or ''} | authors: "
                     f"{', '.join(i.get('authors') or []) if isinstance(i.get('authors'), list) else i.get('authors') or ''} | status line: {line}\n"
                     f"{text[:MAX_SOURCE_CHARS]}{' [cut here]' if cut else ''}\n>>>")
    parts += ["", "SCRIPT:", script or ""]
    return "\n".join(parts)


def _flat(s: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", (s or "").lower()))


@dataclass
class RefereeResult:
    objections: List[Dict[str, Any]] = field(default_factory=list)      # one row per sentence: {sentence, models, kinds, reasons, agreed}
    dropped: Dict[str, int] = field(default_factory=dict)              # model -> objections whose sentence was not in the script
    errors: Dict[str, str] = field(default_factory=dict)               # model -> why it gave no answer
    members: List[str] = field(default_factory=list)
    advisory: bool = False                                             # a supplied script: the read informs the packet and never holds
    reads: int = 1                                                     # how many reads this result combines (two, for a generated script)
    valid: Optional[List[str]] = None                                  # the judges whose read was valid (every read, when combined)
    first_read: Optional[Dict[str, Any]] = None                        # the read before the repair round, as a summary
    repair_rounds: int = 0

    @property
    def agreed(self) -> List[Dict[str, Any]]:
        return [o for o in self.objections if o["agreed"]]

    @property
    def hold(self) -> bool:
        """The episode is held, not voiced: an objection both judges raised (in every read this result combines), or a judge that could not
        read the script. An advisory read (a supplied script, which Gary reviews in the packet) never holds (Gary, 2026-12-01)."""
        if self.advisory:
            return False
        return bool(self.errors) or len(self.valid_judges) < MIN_VALID_READS or (HOLD_ON_AGREEMENT and bool(self.agreed))

    @property
    def valid_judges(self) -> List[str]:
        """The judges with a valid read. A record from before this field: the members without an error."""
        if self.valid is not None:
            return [m for m in self.valid if m not in self.errors]
        return [m for m in self.members if m not in self.errors]

    def to_dict(self) -> Dict[str, Any]:
        return {"members": self.members, "objections": self.objections, "agreed": len(self.agreed), "dropped": self.dropped,
                "errors": self.errors, "valid": self.valid_judges, "hold": self.hold, "advisory": self.advisory, "reads": self.reads,
                "first_read": self.first_read, "repair_rounds": self.repair_rounds}

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "RefereeResult":
        return cls(objections=list(d.get("objections") or []), dropped=dict(d.get("dropped") or {}), errors=dict(d.get("errors") or {}),
                   members=list(d.get("members") or []), advisory=bool(d.get("advisory")), reads=int(d.get("reads") or 1),
                   valid=list(d["valid"]) if isinstance(d.get("valid"), list) else None,
                   first_read=d.get("first_read"), repair_rounds=int(d.get("repair_rounds") or 0))

    def summary(self) -> Dict[str, Any]:
        return {"agreed": len(self.agreed), "objections": len(self.objections), "errors": dict(self.errors)}


def combine(a: "RefereeResult", b: "RefereeResult") -> "RefereeResult":
    """Two reads of the same script as one result (Gary, 2026-12-01: the referee is not consistent between reads). Every objection of either
    read is kept for the packet; an objection is AGREED only if both judges raised it in BOTH reads, so only that can hold the episode."""
    rows: Dict[str, Dict[str, Any]] = {}
    for read, res in (("1", a), ("2", b)):
        for o in res.objections:
            key = _flat(o["sentence"])
            match = next((k for k in rows if k in key or key in k), None)
            row = rows.setdefault(match or key, {"sentence": o["sentence"], "models": [], "kinds": [], "reasons": {}, "agreed_in": []})
            for m in o.get("models") or []:
                if m not in row["models"]:
                    row["models"].append(m)
            for k in o.get("kinds") or []:
                if k not in row["kinds"]:
                    row["kinds"].append(k)
            for m, r in (o.get("reasons") or {}).items():
                row["reasons"][f"{m} (read {read})"] = r
            if o.get("agreed"):
                row["agreed_in"].append(read)
    out = list(rows.values())
    for r in out:
        r["agreed"] = r["agreed_in"] == ["1", "2"]
    out.sort(key=lambda r: (not r["agreed"], -len(r["agreed_in"]), r["sentence"]))
    dropped = {m: a.dropped.get(m, 0) + b.dropped.get(m, 0) for m in set(a.dropped) | set(b.dropped)}
    valid = [m for m in a.valid_judges if m in b.valid_judges]          # a judge counts only if BOTH its reads were valid
    return RefereeResult(objections=out, dropped=dropped, errors={**a.errors, **b.errors}, members=a.members or b.members, reads=2,
                         valid=valid)


def as_violations(result: "RefereeResult") -> List[Dict[str, Any]]:
    """The objections BOTH judges raised, as violations the writer's repair can act on. A single judge's objection is never one: it goes to
    the review packet only (Gary, 2026-12-01)."""
    out = []
    for o in result.agreed:
        reasons = "; ".join(f"{m}: {r}" for m, r in (o.get("reasons") or {}).items())
        out.append({"check": "referee", "kind": "agreed_objection", "find": o["sentence"], "raw": o,
                    "message": f"Two independent referees object to this sentence ({', '.join(o.get('kinds') or [])}): \"{o['sentence'][:220]}\". "
                               f"Their reasons: {reasons[:500]}. Rewrite it to say only what the source it credits states, or remove it."})
    return out


def parse(reply: str, script: str) -> (List[Dict[str, Any]], int):
    """The objections in one reply whose sentence occurs in the script, and how many were dropped because it did not."""
    # Strict (json_reply, #274): a reply that is not a JSON object with an "objections" list raises, so the read is retried and then recorded
    # as an error (which holds the episode); it is never read as "no objections".
    from json_reply import StructuredReplyError, parse_json_reply
    data = parse_json_reply(reply, caller="referee", required={"objections": list})
    # Every entry is validated first (Codex review 6301428832): one malformed entry (not an object, a field missing or wrongly typed, a kind
    # the prompt does not offer) fails the whole read. Only then are valid objections whose sentence is not in the script dropped and counted.
    from json_reply import check_object
    objections = []
    for n, o in enumerate(data["objections"], 1):
        check_object(o, f"referee: objection {n}", OBJECTION_FIELDS)
        if o["kind"] not in KINDS:
            raise StructuredReplyError(f"referee: objection {n}: the kind {o['kind'][:40]!r} is not one the prompt offers")
        objections.append(o)
    flat_script = _flat(script)
    kept, dropped = [], 0
    for o in objections:
        s = o["sentence"].strip()
        if len(_flat(s)) < 12 or _flat(s) not in flat_script:
            dropped += 1
            continue
        kept.append({"sentence": s, "kind": o["kind"], "reason": o["reason"][:400], "source": o["source"][:12]})
    return kept, dropped


def merge(per_model: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    rows: Dict[str, Dict[str, Any]] = {}
    for model, objs in per_model.items():
        for o in objs:
            key = _flat(o["sentence"])
            # Two judges may quote the same sentence with a clause more or less: one quotation inside the other is the same sentence.
            match = next((k for k in rows if k in key or key in k), None)
            row = rows.setdefault(match or key, {"sentence": o["sentence"], "models": [], "kinds": [], "reasons": {}})
            if model not in row["models"]:
                row["models"].append(model)
            if o["kind"] not in row["kinds"]:
                row["kinds"].append(o["kind"])
            row["reasons"][model] = o["reason"]
    n = len(per_model)
    out = list(rows.values())
    for r in out:
        r["agreed"] = n >= 2 and len(r["models"]) >= 2
    out.sort(key=lambda r: (not r["agreed"], r["sentence"]))
    return out


async def referee(run, script: str, calls: Optional[Dict[str, LlmCall]] = None, retries: int = 2,
                  sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep) -> RefereeResult:
    """Run every member on the script. `calls` maps a model name to its call (production calls from `production_calls`)."""
    calls = calls if calls is not None else production_calls()
    user = prompt(run, script)
    result = RefereeResult(members=list(calls))
    per_model: Dict[str, List[Dict[str, Any]]] = {}
    for model, call in calls.items():
        for attempt in range(retries + 1):
            try:
                kept, dropped = parse(await call(SYSTEM, user), script)
                per_model[model] = kept
                result.dropped[model] = dropped
                break
            except Exception as e:  # noqa: BLE001 - a model error is retried; one that outlasts the retries is recorded and holds the episode
                if attempt >= retries:
                    result.errors[model] = f"{type(e).__name__}: {str(e)[:160]}"
                else:
                    await sleep(2)
    result.objections = merge(per_model)
    result.valid = [m for m in per_model if m not in result.errors]
    return result


# --- production calls ------------------------------------------------------------------------------------------------------------------
def _openai_call(model: str, api_key: str, post=None) -> LlmCall:
    import requests
    send = post or requests.post

    async def call(system: str, user: str) -> str:
        def go() -> str:
            r = send("https://api.openai.com/v1/chat/completions", headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                     json={"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                           "max_completion_tokens": MAX_OUTPUT_TOKENS, "temperature": 0, "response_format": {"type": "json_object"}}, timeout=180)
            if r.status_code != 200:
                raise RuntimeError(f"{model} answered HTTP {r.status_code}: {r.text[:200]}")
            choice = r.json()["choices"][0]
            if choice.get("finish_reason") not in (None, "stop"):
                raise RuntimeError(f"{model} stopped with {choice.get('finish_reason')}")
            return choice["message"]["content"] or ""
        return await asyncio.to_thread(go)
    return call


def _gemini_call(model: str, api_key: str, post=None) -> LlmCall:
    """The Google judge. Its model is pinned by the roster (ROSTER_B), not by gemini_model.GEMINI_MODEL: the referee's judges are the
    models the evaluation measured, so a GEMINI_MODEL override must not change them (the one documented exception in
    tests/unit/test_gemini_model.py). Its settings are explicit, as for every Gemini call: temperature 0, JSON out, an output limit of
    REFEREE_GEMINI_MAX_OUTPUT_TOKENS (32768), and thinking at REFEREE_GEMINI_THINKING_LEVEL ("medium"). Not the eval's "low": the eval
    checks single claims, while the referee hunts for objections across a whole script, and at "low" it barely read (Gary, 2026-12-11)."""
    from gemini_model import log_model_version, reply_text, rest_payload, rest_request

    async def call(system: str, user: str) -> str:
        def go() -> str:
            body = rest_request(user, model, REFEREE_GEMINI_MAX_OUTPUT_TOKENS, system=system, temperature=0, json_mode=True,
                                thinking_level=REFEREE_GEMINI_THINKING_LEVEL)
            payload = rest_payload(body, api_key, model, timeout=180, post=post)
            log_model_version(model, payload, "referee")
            return reply_text(payload)
        return await asyncio.to_thread(go)
    return call


def production_calls(openai_key: Optional[str] = None, google_key: Optional[str] = None) -> Dict[str, LlmCall]:
    """The two members with the service's keys (loaded into the environment at start-up from Secret Manager). A missing key is not an
    error here: the member is given a call that raises, so the read is recorded as not done and the episode is held."""
    okey = openai_key if openai_key is not None else os.environ.get("OPENAI_API_KEY", "")
    gkey = google_key if google_key is not None else (os.environ.get("GOOGLE_AI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "")

    def missing(name: str) -> LlmCall:
        async def call(system: str, user: str) -> str:
            raise RuntimeError(f"no API key for {name}")
        return call

    out: Dict[str, LlmCall] = {}
    for provider, model in REFEREE_MEMBERS:
        if provider == "openai":
            out[model] = _openai_call(model, okey) if okey else missing(model)
        else:
            out[model] = _gemini_call(model, gkey) if gkey else missing(model)
    return out
