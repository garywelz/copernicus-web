"""The provenance card of an episode about a discovered result, and the paragraph Gary reads before a Tier 2 episode is voiced.

The card has six fields:

  posed_by      who posed the problem
  found_by      who found the result (a person, an AI system, both)
  verified_by   who says they checked it, and how
  formalized    {"system", "what_checked", "by_whom"}: a formal proof, what it covers, who did it
  refereed      whether it has been through peer review, and where
  status        how a listed source records the problem's standing (Clay's page: "Active"); optional, added 2026-11-30
  status_date   the date the card's statuses were last established

Each field is either NOT STATED - no listed source says it - or a value with at least one SUPPORTING PASSAGE: a quotation from a named listed
source. A quotation is checked against that source's own text (abstract, attached text, passage or statement), ignoring case, punctuation and
accents; one that does not occur there is refused, so the card cannot say more than the sources do. Gary or the producer writes the card; code
only checks it and renders it. Nothing here calls a model.

The card is stored apart from the list (it may quote a transcribed passage, which is private), and only an admin route returns it.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

import curated_sources as cs

FIELDS = ("posed_by", "found_by", "verified_by", "formalized", "refereed", "status", "status_date")
LABELS = {"posed_by": "Posed by", "found_by": "Found by", "verified_by": "Verified by", "formalized": "Formalized",
          "refereed": "Refereed", "status": "Status", "status_date": "Status as of"}
NOT_STATED = "not stated"
MIN_QUOTE_WORDS, MAX_QUOTE_CHARS, MAX_VALUE_CHARS = 3, 400, 300
FORMALIZED_PARTS = ("system", "what_checked", "by_whom")


class CardRefused(ValueError):
    """The card cannot be stored; the message says which field and why."""


def _not_stated(v: Any) -> bool:
    return isinstance(v, str) and v.strip().lower() == NOT_STATED or (isinstance(v, dict) and str(v.get("value", "")).strip().lower() == NOT_STATED)


def _check_support(field: str, support: Any, texts: Dict[str, str], pid_to_item: Dict[str, str]) -> List[Dict[str, str]]:
    if not isinstance(support, list) or not support:
        raise CardRefused(f"{field}: give at least one supporting passage, or '{NOT_STATED}'")
    out = []
    for s in support:
        if not isinstance(s, dict):
            raise CardRefused(f"{field}: each supporting passage is {{'source': 'P1' or an item id, 'quote': '...'}}")
        src, quote = str(s.get("source") or "").strip(), " ".join(str(s.get("quote") or "").split())
        item_id = pid_to_item.get(src, src)
        if item_id not in texts:
            raise CardRefused(f"{field}: '{src}' is not a listed source")
        if len(quote.split()) < MIN_QUOTE_WORDS or len(quote) > MAX_QUOTE_CHARS:
            raise CardRefused(f"{field}: a supporting quotation has {MIN_QUOTE_WORDS} words or more and at most {MAX_QUOTE_CHARS} characters")
        if not cs.text_contains(texts[item_id], quote):
            raise CardRefused(f"{field}: the quotation does not occur in {src}: \"{quote[:80]}\"")
        out.append({"item_id": item_id, "quote": quote})
    return out


MAX_RESULTS = 4
MAX_RESULT_LABEL = 120


def validate(card: Dict[str, Any], items: Sequence[Dict[str, Any]], texts: Dict[str, str], pids: Dict[str, str]) -> Dict[str, Any]:
    """The card as stored. An episode about one result has one card (the six fields); an episode about several - the zeta episode has the
    two-thirds result and the Lean claim - has {"results": [{"result": "label", ...the six fields}, ...]}, one card per result. Raises
    CardRefused."""
    if isinstance(card, dict) and "results" in card:
        if set(card) != {"results"} or not isinstance(card["results"], list) or not (1 <= len(card["results"]) <= MAX_RESULTS):
            raise CardRefused(f"'results' is a list of one to {MAX_RESULTS} cards, and nothing else is given beside it")
        out = []
        for n, c in enumerate(card["results"], start=1):
            if not isinstance(c, dict):
                raise CardRefused(f"result {n}: a card is an object")
            label = " ".join(str(c.get("result") or "").split())
            if not label or len(label) > MAX_RESULT_LABEL:
                raise CardRefused(f"result {n}: name the result in at most {MAX_RESULT_LABEL} characters")
            try:
                one = _validate_one({k: v for k, v in c.items() if k != "result"}, items, texts, pids)
            except CardRefused as e:
                raise CardRefused(f"result {n} ({label}): {e}")
            out.append({"result": label, **one})
        return {"results": out}
    return _validate_one(card, items, texts, pids)


def _validate_one(card: Dict[str, Any], items: Sequence[Dict[str, Any]], texts: Dict[str, str], pids: Dict[str, str]) -> Dict[str, Any]:
    """One card: every field present, each NOT STATED or a value with checked support. `texts` maps item id -> the source's full text;
    `pids` maps item id -> its P number (a quotation may name its source either way)."""
    if not isinstance(card, dict):
        raise CardRefused("the card is an object with the six fields")
    unknown = sorted(set(card) - set(FIELDS))
    if unknown:
        raise CardRefused(f"unknown fields: {', '.join(unknown)}")
    pid_to_item = {p: i for i, p in pids.items()}
    out: Dict[str, Any] = {}
    for f in FIELDS:
        v = card.get(f)
        if v is None or _not_stated(v):
            out[f] = {"value": NOT_STATED}
            continue
        if not isinstance(v, dict):
            raise CardRefused(f"{f}: give {{'value': ..., 'support': [...]}} or '{NOT_STATED}'")
        if f == "formalized":
            value = {k: " ".join(str((v.get("value") or {}).get(k) or "").split()) for k in FORMALIZED_PARTS} if isinstance(v.get("value"), dict) else None
            if not value or not all(value.values()) or any(len(x) > MAX_VALUE_CHARS for x in value.values()):
                raise CardRefused(f"formalized: the value is {{'system', 'what_checked', 'by_whom'}}, each given, at most {MAX_VALUE_CHARS} characters")
        elif f == "status_date":
            value = str(v.get("value") or "").strip()
            if not cs._DATE.match(value) or not cs._real_date(value):
                raise CardRefused("status_date: a real date, YYYY-MM-DD")
        else:
            value = " ".join(str(v.get("value") or "").split())
            if not value or len(value) > MAX_VALUE_CHARS:
                raise CardRefused(f"{f}: a value of at most {MAX_VALUE_CHARS} characters")
        support = _check_support(f, v.get("support"), texts, pid_to_item) if f != "status_date" or v.get("support") else []
        out[f] = {"value": value, "support": support}
    # A card that calls the result refereed must have a peer-reviewed source saying so: the class of the item is the record.
    ref = out["refereed"]
    if ref["value"] != NOT_STATED and not any(next((i for i in items if i["item_id"] == s["item_id"]), {}).get("class") == cs.PEER_REVIEWED
                                              for s in ref["support"]):
        if not re.match(r"^(?:no|not)\b", ref["value"], re.I):
            raise CardRefused("refereed: only a peer-reviewed listed source can support a value other than 'no ...' or 'not stated'")
    return out


def is_organisation(name: str) -> bool:
    """A body, not a person: a collective word ("Institute", "Initiative", "Collaboration"; reference_sections.is_collective) or a word in
    capitals ("Lean FRO"). Its name is shown whole: cutting it to a "surname" gave "FRO and Initiative" (2026-11-30)."""
    from reference_sections import is_collective
    return is_collective(name) or any(len(w) >= 2 and w.isupper() and w.isalpha() for w in (name or "").split())


def short_name(name: str) -> str:
    """A person by surname, a body by its whole name."""
    n = (name or "").strip()
    return n if is_organisation(n) or " " not in n else n.split()[-1]


def card_hash(card: Dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(card, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def paragraph(card: Dict[str, Any], items: Sequence[Dict[str, Any]], pids: Dict[str, str]) -> str:
    """The provenance paragraph: one sentence per field, each with its source and its quotation, or 'no listed source states it'. A card with
    several results gives one block per result, headed by its label."""
    if "results" in (card or {}):
        return "\n\n".join(f"{c['result']}\n" + paragraph({k: v for k, v in c.items() if k != "result"}, items, pids) for c in card["results"])
    by_id = {i["item_id"]: i for i in items}

    def who(item_id: str) -> str:
        i = by_id.get(item_id) or {}
        a = i.get("authors") or []
        names = a if isinstance(a, list) else [a]
        shown = [short_name(n) for n in names[:2]] or [i.get("title") or "the source"]
        lead = shown[0] + (" et al." if len(names) > 2 else (" and " + shown[1] if len(names) == 2 else ""))
        return f"{lead} ({pids.get(item_id, '?')}, {i.get('class', '').replace('_', ' ')})"

    out = []
    for f in FIELDS:
        v = card.get(f) or {"value": NOT_STATED}
        label = LABELS[f]
        if v["value"] == NOT_STATED:
            out.append(f"{label}: no listed source states it.")
            continue
        value = v["value"]
        if f == "formalized":
            by = value["by_whom"]
            # "by not named" (2026-11-30): a by_whom that says it is not stated is said as such, not as a name
            by_part = f"who did it is {by}" if re.match(r"^(?:not|no)\b", by, re.I) else f"by {by}"
            value = f"{value['system']}, covering {value['what_checked']}, {by_part}"
        sup = "; ".join(f"{who(s['item_id'])}: “{s['quote']}”" for s in v.get("support") or [])
        out.append(f"{label}: {value}" + (f" — {sup}." if sup else "."))
    return "\n".join(out)
