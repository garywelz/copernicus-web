"""Deterministic review gates added for the December pilot (Gary's design, 2026-11-29). None calls a model.

  title status   the episode title is framed by the status of what it reports: a claim that rests on a company release, a public statement,
                 or preprints alone is a question or an attributed claim, never settled fact; and the title never says proved, verified,
                 certified, confirmed, solved or settled in its own voice.
  numbers        every number the script says is a number one of the listed sources states (an abstract, attached text, a passage, a
                 statement, a title, or a recorded date). Numbers are compared by VALUE, because a script says "five thousand" and
                 "two-thirds" where a source writes 5,000 and $\\frac{2}{3}$. A spoken number also passes when it is a source's value ROUNDED
                 to the decimal places spoken ("seven point one zero three" for 7.103205334137, rounding half up). A number cut short
                 ("seven point one zero one eight" for 7.101862832357, which rounds to 7.1019) or approximated in another form ("one in
                 five" for 19%) is a different number and is refused (Gary, 2026-11-30).
                 A WHOLE number spoken for a source's decimal value passes only when the script says so (Gary, 2026-11-30): after
                 "about", "roughly" or "approximately" it must be the value rounded; "more than X" needs a source value just above X
                 (X < value < X + 1), "less than X" one just below (X - 1 < value < X). A bare whole number for a decimal fails:
                 "sixty-seven percent" for 67.25% fails, "more than sixty-seven percent" and "about sixty-seven percent" pass.
  tier           1: voiced, then reviewed. 2: any Anthropic or Claude result, and any list holding a public statement or a verification
                 record - Gary reads the provenance paragraph before voicing. Tier 3 (the Millennium-claims cluster) is Gary's call and is
                 never inferred here.

Each check returns violations shaped like the other curated checks ({"check", "kind", "sentence", "message", ...}); a violation is fed back
to the writer and, on the final text, fails the episode.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import curated_checks as cc
import curated_sources as cs

# --- numbers ------------------------------------------------------------------------------------------------------------------------
_UNITS = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                                       "sixteen seventeen eighteen nineteen".split())}
_TENS = {w: 10 * n for n, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if w != "_"}
_SCALES = {"hundred": 100, "thousand": 1000, "million": 10 ** 6, "billion": 10 ** 9, "trillion": 10 ** 12}
_DENOMS = {"half": 2, "halves": 2, "third": 3, "thirds": 3, "quarter": 4, "quarters": 4, "fourth": 4, "fourths": 4, "fifth": 5, "fifths": 5,
           "sixth": 6, "sixths": 6, "seventh": 7, "sevenths": 7, "eighth": 8, "eighths": 8, "ninth": 9, "ninths": 9, "tenth": 10, "tenths": 10,
           "eleventh": 11, "elevenths": 11, "twelfth": 12, "twelfths": 12}
_PERCENT = {"percent", "per cent", "percentage"}
SMALL_EXEMPT = 3          # a bare "one", "two" or "three" is counting language ("two papers", "three sources"), not a claim to check

_DIGITS = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?:\s*/\s*(\d+))?(\s*(?:%|percent\b|per cent\b))?", re.I)
_FRAC_TEX = re.compile(r"\\d?frac\s*\{\s*(\d+)\s*\}\s*\{\s*(\d+)\s*\}")
_TOKEN = re.compile(r"[a-z]+|\d[\d,./]*%?")


def _word_numbers(text: str) -> List[Tuple[str, Fraction, bool, Optional[int]]]:
    """Numbers written as words: (surface, value, is_percent, decimal places spoken; None for a fraction). "five thousand", "sixty-seven
    point two five percent", "two-thirds", "eleven twelfths". A bare ordinal ("the third paper") is not a number."""
    toks = _TOKEN.findall((text or "").lower().replace("-", " "))
    out: List[Tuple[str, Fraction, bool, Optional[int]]] = []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t not in _UNITS and t not in _TENS:
            i += 1
            continue
        start, total, current = i, 0, 0
        while i < len(toks) and (toks[i] in _UNITS or toks[i] in _TENS or toks[i] in _SCALES or toks[i] == "and"):
            w = toks[i]
            if w == "and":
                # "one hundred and five" is one number; "two and three generators" is two
                if toks[i - 1] in _SCALES and i + 1 < len(toks) and (toks[i + 1] in _UNITS or toks[i + 1] in _TENS):
                    i += 1
                    continue
                break
            if w in _UNITS:
                current += _UNITS[w]
            elif w in _TENS:
                current += _TENS[w]
            elif w == "hundred":
                current = (current or 1) * 100
            else:
                total += (current or 1) * _SCALES[w]
                current = 0
            i += 1
        value = Fraction(total + current)
        places = 0
        if i < len(toks) and toks[i] == "point":
            digits = ""
            j = i + 1
            while j < len(toks) and toks[j] in _UNITS and _UNITS[toks[j]] < 10:
                digits += str(_UNITS[toks[j]])
                j += 1
            if digits:
                value += Fraction(int(digits), 10 ** len(digits))
                places = len(digits)
                i = j
        if i < len(toks) and toks[i] in _DENOMS and value > 0:
            # "two thirds", "seven eighths"; a singular denominator only after "one" ("one third"), never "the third"
            if toks[i].endswith("s") or toks[i] == "halves" or value == 1:
                value = value / _DENOMS[toks[i]]
                i += 1
                out.append((" ".join(toks[start:i]), value, False, None))
                continue
        pct = i < len(toks) and toks[i] in ("percent", "percentage")
        if pct:
            i += 1
        out.append((" ".join(toks[start:i]), value, pct, places))
    return out


def _digit_numbers(text: str) -> List[Tuple[str, Fraction, bool, Optional[int]]]:
    out = []
    t = _FRAC_TEX.sub(lambda m: f"{m.group(1)}/{m.group(2)}", text or "")
    for m in _DIGITS.finditer(t):
        whole, dec, den, pct = m.group(1).replace(",", ""), m.group(2), m.group(3), m.group(4)
        v = Fraction(int(whole)) + (Fraction(int(dec), 10 ** len(dec)) if dec else 0)
        if den and int(den):
            v = v / int(den)
        out.append((m.group(0).strip(), v, bool(pct), None if den else (len(dec) if dec else 0)))
    return out


def _numbers_with_places(text: str) -> List[Tuple[str, Fraction, bool, Optional[int]]]:
    return _digit_numbers(text) + _word_numbers(text)


def numbers_in(text: str) -> List[Tuple[str, Fraction, bool]]:
    """(surface, value, is_percent) for every number in `text`, in digits or in words."""
    return [n[:3] for n in _numbers_with_places(text)]


def _round_half_up(v: Fraction, places: int) -> Fraction:
    scale = 10 ** places
    return Fraction(math.floor(v * scale + Fraction(1, 2)), scale)


def rounds_to(spoken: Fraction, places: Optional[int], have: Set[Fraction]) -> bool:
    """Whether a source value, rounded half up to the decimal places spoken (one or more), is the spoken number. A fraction ("two thirds")
    has no places and is matched exactly, by the caller; a whole number is judged by `whole_number_passes`."""
    if not places:
        return False
    return any(_round_half_up(s, places) == spoken for s in have)


_APPROX = re.compile(r"\b(?:about|roughly|approximately)\s+$")
_MORE = re.compile(r"\bmore\s+than\s+$")
_LESS = re.compile(r"\b(?:less|fewer)\s+than\s+$")


def qualifier(sentence: str, surface: str) -> Optional[str]:
    """'approx', 'more' or 'less' when the words just before the number say so; None for a bare number."""
    flat = re.sub(r"\s+", " ", (sentence or "").lower().replace("-", " "))
    at = flat.find(surface.lower())
    if at < 0:
        return None
    before = flat[:at]
    return "approx" if _APPROX.search(before) else "more" if _MORE.search(before) else "less" if _LESS.search(before) else None


def whole_number_passes(spoken: Fraction, qual: Optional[str], have: Set[Fraction]) -> bool:
    """A whole number spoken for a decimal value: rounded after about/roughly/approximately, or the bound "more than" / "less than" states,
    against a value within one unit of it. A bare whole number for a decimal is refused."""
    decimals = [s for s in have if s.denominator != 1]
    if qual == "approx":
        return any(_round_half_up(s, 0) == spoken for s in decimals)
    if qual == "more":
        return any(spoken < s < spoken + 1 for s in decimals)
    if qual == "less":
        return any(spoken - 1 < s < spoken for s in decimals)
    return False


# A registry abstract loses its superscripts: "3 × 10^7" arrives as "3 × 107" and "10^8-fold" as "108-fold". A source's 10k after a times sign,
# or before "-fold", is therefore also read as ten to the power k. Only the SOURCE side is read both ways, so this can only let a script's
# number match, never invent one in the script.
_POWER = re.compile(r"(?:(\d+(?:\.\d+)?)\s*[×x]\s*)10\^?(\d{1,2})\b|\b10\^?(\d{1,2})(?=\s*-?\s*fold\b)")


def _values(text: str) -> Set[Fraction]:
    """Every value a source states, with each percentage also as its fraction and each fraction also as a percentage."""
    vals: Set[Fraction] = set()
    for _, v, pct in numbers_in(text):
        vals.add(v)
        vals.add(v / 100 if pct else v * 100)
    for m in _POWER.finditer(text or ""):
        mant = Fraction(m.group(1)) if m.group(1) else Fraction(1)
        vals.add(mant * 10 ** int(m.group(2) or m.group(3)))
    return vals


def _source_corpus(run) -> str:
    parts = []
    for i in run.items:
        parts += [i.get("title") or "", (i.get("confirmation") or {}).get("title") or "", i.get("evidence_text") or "",
                  str(i.get("year") or ""), str(i.get("date") or ""), str((i.get("confirmation") or {}).get("date") or "")]
        from curated_mode import PASSAGE_KEY, readable_date
        parts.append(i.get(PASSAGE_KEY) or "")
        d = i.get("date") or (i.get("confirmation") or {}).get("date")
        parts.append(readable_date(d) if d else "")
    return "\n".join(p for p in parts if p)


def _strip_code_sentences(script: str, run) -> str:
    """The script without the status sentences the code wrote: their dates ("as of 29 November 2026") are the record's, not a claim."""
    import status_sentences
    out = script or ""
    for r in status_sentences.required(run):
        for t in (r.get("clause"), r.get("follow")):
            if t:
                out = re.sub(re.escape(t), " ", out, flags=re.I)
    return out


def check_numbers(script: str, run) -> List[Dict[str, Any]]:
    """Every number in the script that no listed source states. A bare one, two or three in words is counting language and is not checked;
    an ordinal is not a number."""
    have = _values(_source_corpus(run))
    out: List[Dict[str, Any]] = []
    seen: Set[Tuple[str, str]] = set()
    for s in cc.split_sentences(cc.dialogue_text(_strip_code_sentences(script, run))):
        for surface, v, pct, places in _numbers_with_places(s):
            is_digits = bool(re.search(r"\d", surface))
            if not pct and not is_digits and v.denominator == 1 and v <= SMALL_EXEMPT:
                continue
            want = v / 100 if pct else v
            if v in have or want in have or rounds_to(v, places, have):
                continue
            if places == 0 and whole_number_passes(v, qualifier(s, surface), have):
                continue
            key = (surface, s)
            if key in seen:
                continue
            seen.add(key)
            out.append({"check": "numbers", "kind": "number_not_in_sources", "sentence": s, "number": surface,
                        "message": f"The number \"{surface}\" is not stated in any listed source: \"{s[:220]}\". Use the number as a source "
                                   "gives it, or rounded correctly to the places you say, or leave it out. A whole number for a decimal needs "
                                   "\"about\", \"roughly\" or \"approximately\", or a true \"more than\" / \"less than\". A number cut short, or put "
                                   "another way (\"one in five\" for 19%), counts as a different number."})
    return out


# --- title status ----------------------------------------------------------------------------------------------------------------------
_TITLE_OWN_VOICE = re.compile(r"\b(?:prov(?:ed|en|es)|verif(?:y|ies|ied)|certif(?:y|ies|ied)|confirm(?:s|ed)?|solv(?:es|ed)|settl(?:es|ed)|"
                              r"resolv(?:es|ed)|breakthrough)\b", re.I)
_TITLE_ATTRIBUTION = re.compile(r"\b(?:says?|said|claims?|claimed|reports?|reported|announces?|announced|argues?|argued|asserts?|according to|"
                                r"purports?)\b", re.I)


def claim_status_items(run) -> List[Dict[str, Any]]:
    """The listed items whose result is a claim not established by peer review: a standing company release, a public statement - and every
    preprint, when preprints are all there is."""
    items = [i for i in run.items if i["class"] != cs.COMMENTARY and i["class"] != cs.VERIFICATION_RECORD]
    out = [i for i in items if i["class"] == cs.PUBLIC_STATEMENT
           or (i["class"] == cs.COMPANY_RELEASE and run.status_of(i) != cc.STATUS_WITHDRAWN)]
    if items and all(i["class"] == cs.PREPRINT for i in items):
        out += items
    return out


def check_title_status(title: str, run) -> List[Dict[str, Any]]:
    t = (title or "").strip()
    if not t:
        return []
    question = t.endswith("?")
    attributed = bool(_TITLE_ATTRIBUTION.search(t))
    out: List[Dict[str, Any]] = []
    m = _TITLE_OWN_VOICE.search(t)
    if m and not question and not attributed:
        out.append({"check": "title_status", "kind": "title_own_voice_status", "sentence": t, "term": m.group(0),
                    "message": f"The title says \"{m.group(0)}\" in its own voice: \"{t}\". A title may ask it as a question or attribute it "
                               "(\"X says ...\"), never state it as settled."})
    claims = claim_status_items(run)
    if claims and not question and not attributed and not re.search(r"\bclaims?\b", t, re.I):
        out.append({"check": "title_status", "kind": "title_not_status_framed", "sentence": t,
                    "message": f"The title \"{t}\" states as fact what rests on " +
                               ", ".join(sorted({i['class'].replace('_', ' ') for i in claims})) +
                               ". Frame it by its status: a question (\"Is ...?\") or an attributed claim (\"X says ...\")."})
    return out


# --- tier -----------------------------------------------------------------------------------------------------------------------------
_ANTHROPIC = re.compile(r"\b(?:anthropic|claude)\b", re.I)


def tier_of(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """{"tier": 1 or 2, "reasons": [...]}. Tier 2 for a public statement or a verification record on the list, and for any source that names
    Anthropic or Claude (its authors, company, title or text). Tier 3 is never inferred: Gary sets it."""
    reasons: List[str] = []
    for i in items:
        if i.get("class") in cs.STATEMENT_CLASSES:
            reasons.append(f"{i.get('class').replace('_', ' ')}: {(i.get('title') or '')[:80]}")
        hay = " ".join([i.get("title") or "", " ".join(i.get("authors") or []) if isinstance(i.get("authors"), list) else str(i.get("authors") or ""),
                        i.get("company") or "", (i.get("confirmation") or {}).get("company") or "", i.get("evidence_text") or ""])
        m = _ANTHROPIC.search(hay)
        if m:
            reasons.append(f"names {m.group(0)}: {(i.get('title') or '')[:80]}")
    return {"tier": 2 if reasons else 1, "reasons": reasons}
