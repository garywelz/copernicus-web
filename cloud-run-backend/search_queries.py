"""Focused arXiv queries for a topic (fix 4, stage i).

The pipeline used to send the whole topic sentence to arXiv as ``all:<sentence>``. arXiv ranks by how many of the sentence's words a
paper contains, so generic words ("mathematics library proof built") outrank the one paper that is exactly about the question: for
"Proof dependency graphs in formal mathematics libraries: what the network structure of mathlib and Metamath reveals about how
mathematics is built" the top 15 held the Lean library paper, mizar-items, two didactics essays and a music-and-mathematics paper,
and not arXiv 2604.24797, "The Network Structure of Mathlib".

This module makes two to three extra, focused queries (2 or 3 distinctive terms joined with AND) to run alongside the full sentence,
and scores candidates by how many of those distinctive terms they contain so the focused hits are not buried. A model proposes the
queries (temperature 0, validated by code); if it is unavailable or answers nothing valid, a deterministic fallback builds them from
the topic words. Nothing here calls arXiv or knows about Firestore; ``llm_call`` is injected so tests run offline.
"""
from __future__ import annotations

import logging
import re
from typing import Any, Awaitable, Callable, Dict, Iterable, List, Optional, Sequence

from json_reply import StructuredReplyError, parse_json_reply

logger = logging.getLogger(__name__)

LlmCall = Callable[[str, str], Awaitable[str]]  # (system, user) -> JSON text

MAX_FOCUSED_QUERIES = 3
TERM = r"(?:all|ti|abs):[A-Za-z0-9]{2,40}"
VALID_QUERY = re.compile(rf"^{TERM}(?: AND {TERM}){{1,2}}$")

SYSTEM = "You write search queries for the arXiv API. You return JSON only."
INSTRUCTIONS = (
    "Write {n} arXiv API search_query strings that would find papers that directly analyse this research question.\n"
    "Each query joins 2 or 3 terms with AND, each term written as all:word where word is ONE plain word of letters and digits (no hyphens, "
    "no compounds, no phrases), for example \"all:mathlib AND all:network AND all:dependency\". Two terms are often better than three: "
    "every extra term can make the query match nothing.\n"
    "Prefer distinctive technical terms and names (software, libraries, methods, datasets, organisms, instruments) over generic words "
    "such as mathematics, proof, study, analysis, formal, library, method. Use a different combination in each query, and put the most "
    "specific names in more than one of them.\n"
    "Return JSON: {{\"queries\": [\"all:a AND all:b\", ...]}}."
)

_STOP = set("""a an the and or of in on at to for from with without by as is are was were be been being this that these those it its their
what which who whom whose how why when where whether if then than so such into onto about above below between among through during before
after over under again further once here there both each few more most other some any no nor not only own same too very can will just
should now reveals reveal revealed shows show showed built build using use used via per vs versus new""".split())
_GENERIC = set("""study studies analysis analyses approach approaches based role roles review overview effect effects impact impacts understanding
exploring explore investigating investigation implications implication toward towards case work works paper papers research method methods
methodology model models system systems framework frameworks application applications problem problems question questions""".split())


def topic_terms(topic: str) -> List[str]:
    """The topic's content words in order, lower-cased, without stop words and generic research words (duplicates removed)."""
    out, seen = [], set()
    for w in re.findall(r"[A-Za-z][A-Za-z0-9\-]{2,}", topic or ""):
        lw = w.lower().strip("-")
        if lw in _STOP or lw in _GENERIC or lw in seen or len(lw) < 3:
            continue
        seen.add(lw)
        out.append(lw)
    return out


def fallback_queries(topic: str, n: int = MAX_FOCUSED_QUERIES) -> List[str]:
    """No model: consecutive content words, three at a time ("network structure mathlib" in the example topic). Weak but deterministic."""
    terms = topic_terms(topic)
    queries = []
    for i in range(0, len(terms), 3):
        chunk = terms[i:i + 3]
        if len(chunk) >= 2:
            queries.append(" AND ".join(f"all:{t}" for t in chunk))
    # prefer the chunks from the middle and end of the topic (the subtitle usually holds the specific question) when there are too many
    return queries[-n:] if len(queries) > n else queries


def valid_queries(candidates: Iterable[object], n: int = MAX_FOCUSED_QUERIES) -> List[str]:
    out = []
    for c in candidates:
        q = re.sub(r"\s+", " ", str(c or "")).strip()
        if VALID_QUERY.match(q) and q.lower() not in [x.lower() for x in out]:
            out.append(q)
    return out[:n]


def parse_queries(raw: str, n: int = MAX_FOCUSED_QUERIES) -> List[str]:
    """The model's queries, strictly (#274, Codex review 6301428832): a JSON object whose "queries" list holds 1 to n distinct strings, each
    a valid focused query. One invalid element rejects the whole list (StructuredReplyError); nothing is filtered out element by element."""
    items = parse_json_reply(raw, caller="focused queries", required={"queries": list})["queries"]
    if not 1 <= len(items) <= n:
        raise StructuredReplyError(f"focused queries: the reply has {len(items)} queries, not 1 to {n}")
    out: List[str] = []
    for i, q in enumerate(items, 1):
        if not isinstance(q, str) or not VALID_QUERY.match(q.strip()):
            raise StructuredReplyError(f"focused queries: query {i} is not a valid focused query")
        if q.strip().lower() in [x.lower() for x in out]:
            raise StructuredReplyError(f"focused queries: query {i} repeats an earlier one")
        out.append(q.strip())
    return out


async def focused_queries(topic: str, llm_call: Optional[LlmCall] = None, n: int = MAX_FOCUSED_QUERIES,
                          trace: Optional[List[Dict[str, Any]]] = None, caller: str = "research.focused_queries") -> List[str]:
    """Up to n valid focused queries for the topic. With a model: its queries, validated as a whole (parse_queries). If the call fails or
    the reply is invalid, the deterministic queries are used: a kept fallback that is never silent. It logs a WARNING naming the caller and
    the reason and appends a record to ``trace`` (written to the job as research_fallbacks). Without a model the deterministic queries are
    the plan, not a fallback, and nothing is recorded."""
    if llm_call is not None:
        try:
            raw = await llm_call(SYSTEM, INSTRUCTIONS.format(n=n) + f"\n\nRESEARCH QUESTION:\n{topic}")
            return parse_queries(raw, n)
        except Exception as e:  # noqa: BLE001 - every failure takes the recorded fallback below
            reason = f"{type(e).__name__}: {str(e)[:200]}"
            logger.warning("%s: the model's focused queries failed (%s); using deterministic queries", caller, reason)
            if trace is not None:
                trace.append({"stage": "focused_queries", "caller": caller, "fallback": "deterministic_queries", "reason": reason})
    return valid_queries(fallback_queries(topic, n), n)


def query_terms(queries: Sequence[str]) -> List[str]:
    """The distinctive words of the focused queries, lower-cased."""
    seen, out = set(), []
    for q in queries:
        for m in re.finditer(r"(?:all|ti|abs):([A-Za-z0-9][A-Za-z0-9\-]+)", q):
            t = m.group(1).lower()
            if t not in seen:
                seen.add(t)
                out.append(t)
    return out


# ---------------------------------------------------------------- distinctive topic terms (fix 7)
# Words that say little about WHICH question a topic asks: broad words of mathematics, computing and research. A topic's distinctive terms are
# its content words minus these ("mathlib", "metamath", "dependency" in the ever-math topic; "network", "graph", "proof" are generic).
GENERIC_TOPIC_STEMS = set("""proof graph formal mathematic mathematical math library network structure theory system model method data learning
algorithm computer computational computation science scientific software language logic framework approach study research paper knowledge information
neural machine analysis technique tool application problem concept general design process development performance experiment result evidence effect factor
role pattern feature type form field area world human time work way""".split())


def stem(word: str) -> str:
    """A light plural stem: dependencies -> dependency, graphs -> graph, libraries -> library, classes -> class."""
    w = (word or "").lower()
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and (w.endswith("sses") or w.endswith("xes") or w.endswith("ches") or w.endswith("shes")):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def distinctive_terms(topic: str) -> List[str]:
    """The topic's distinctive words (lower-case surface forms, in topic order): content words that are not generic."""
    return [w for w in topic_terms(topic) if len(w) >= 4 and stem(w) not in GENERIC_TOPIC_STEMS]


def _stems_in(text: str) -> set:
    return {stem(w) for w in re.findall(r"[a-z0-9][a-z0-9\-]*", (text or "").lower())}


def term_hits(text: str, terms: Sequence[str]) -> set:
    """Which of the terms (as stems) occur in the text."""
    have = _stems_in(text)
    return {stem(t) for t in terms if stem(t) in have}


def keep_focused_paper(title: str, abstract: str, distinctive: Sequence[str]) -> bool:
    """A paper that only a focused query found is kept when its title has a distinctive topic term, or its abstract has at least two different
    ones (one, if the topic has only one). A single mention in an abstract (a tool the paper happens to use) is not enough. With no
    distinctive terms there is nothing to test and the paper is kept."""
    if not distinctive:
        return True
    if term_hits(title, distinctive):
        return True
    need = min(2, len({stem(t) for t in distinctive}))
    return len(term_hits(abstract, distinctive)) >= need


def lexical_score(title: str, abstract: str, terms: Sequence[str], distinctive: Sequence[str] = ()) -> float:
    """2 points for each term in the title, 1 for each in the abstract (a term is a whole word, case-insensitive); a distinctive term counts
    three times as much, so papers that contain the topic's rare words come before papers that only share its generic ones."""
    tw = set(re.findall(r"[a-z0-9][a-z0-9\-]*", (title or "").lower()))
    aw = set(re.findall(r"[a-z0-9][a-z0-9\-]*", (abstract or "").lower()))
    rare = {stem(t) for t in distinctive}
    score = 0.0
    for t in terms:
        weight = 3 if stem(t) in rare else 1
        score += weight * (2 * (t in tw) + 1 * (t in aw))
    return score
