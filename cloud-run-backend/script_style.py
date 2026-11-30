"""Deterministic wording check for generated scripts and descriptions (fix 4, stage a).

The list of banned words and phrases lives in one file, config/banned_phrases.json. A hit is a reason to regenerate (the
sentence is quoted back to the model); after the allowed regenerations the episode fails. Nothing here calls a model, knows about
Firestore or publishes anything.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

CONFIG_PATH = Path(__file__).resolve().parent / "config" / "banned_phrases.json"


class FinalTextCheckError(Exception):
    """The checks run again on the text that is stored and spoken found something the checks on the generated text did not."""

    def __init__(self, reason: str):
        self.reason = reason
        super().__init__("The final script did not pass the checks that were run again on the text to be published (" + reason +
                         "), so no episode was published.")


class BannedPhraseError(Exception):
    """Raised when the script still uses banned wording after the allowed regenerations."""

    def __init__(self, hits: List[Dict[str, Any]]):
        self.hits = hits
        phrases = sorted({h["phrase"] for h in hits})
        super().__init__("The generated script uses overstated or promotional wording (" + ", ".join(phrases) +
                         ") and regeneration did not remove it, so no episode was published.")


def load_banned_phrases(path: Optional[Path] = None) -> List[str]:
    data = json.loads((path or CONFIG_PATH).read_text(encoding="utf-8"))
    phrases = [str(p).strip() for p in data.get("banned_phrases", []) if str(p).strip()]
    if not phrases:
        raise ValueError("banned_phrases.json has no phrases")  # an empty list would silently switch the check off
    return phrases


def _pattern(phrase: str) -> "re.Pattern[str]":
    words = [w for w in re.split(r"[\s\-]+", phrase.strip()) if w]
    return re.compile(r"(?<![A-Za-z])" + r"[\s\-]+".join(re.escape(w) for w in words) + r"[A-Za-z]*", re.I)


def _sentence_around(text: str, start: int, end: int, limit: int = 240) -> str:
    """The sentence containing text[start:end]. A very long sentence is cut to a window around the match, never to its start."""
    left = max(text.rfind(".", 0, start), text.rfind("?", 0, start), text.rfind("!", 0, start), text.rfind("\n", 0, start)) + 1
    ends = [i for i in (text.find(c, end) for c in ".?!\n") if i != -1]
    right = (min(ends) + 1) if ends else len(text)
    sentence = text[left:right]
    if len(sentence) > limit:
        mid = start - left
        lo, hi = max(0, mid - limit // 2), min(len(sentence), mid + (end - start) + limit // 2)
        piece = sentence[lo:hi]
        if lo > 0:
            piece = "... " + piece.split(" ", 1)[-1]
        if hi < len(sentence):
            piece = piece.rsplit(" ", 1)[0] + " ..."
        sentence = piece
    return re.sub(r"\s+", " ", sentence).strip()


_QUOTED = re.compile(r"[“\"]([^”\"\n]{3,400})[”\"]")


def _attributed_quote_span(text: str, start: int, end: int, quote_sources: Sequence[str]) -> bool:
    """Whether text[start:end] sits inside a quotation that a listed source really contains, in a sentence that attributes it. Such a phrase
    is the source's word, reported, not the episode's own wording: "Robin, which its authors call a 'breakthrough', ..." quoted from the paper.
    All three conditions must hold; the quotation is matched against the source ignoring case, punctuation and accents."""
    import curated_checks as cc
    import curated_sources as cs
    for m in _QUOTED.finditer(text):
        if m.start(1) <= start and end <= m.end(1):
            quoted = m.group(1)
            if not any(cs.text_contains(src, quoted) for src in quote_sources if src):
                return False
            sentence = _sentence_around(text, m.start(), m.end(), limit=600)
            return bool(cc._ATTRIBUTION.search(sentence) or cc._ATTRIBUTION_NAMED.search(sentence) or _AS_REPORTS.search(sentence))
    return False


_AS_REPORTS = re.compile(r"\b(?i:as|in)\s+(?:[A-Za-z][\w'’.\-]*\s*){1,4}(?i:puts? it|reports?|writes?|says?|calls? it|describes? it)\b|"
                         r"\b(?:calls?|called|describes?|described|terms?|termed)\s+(?:it|this|them|the \w+)\b")


def banned_phrase_hits(script: str, description: str = "", phrases: Optional[List[str]] = None,
                       quote_sources: Optional[Sequence[str]] = None) -> List[Dict[str, Any]]:
    """Every use of a banned phrase in the script and in the description body (the code-built reference sections are not checked).
    Each hit: phrase (as listed), matched (as written), where, sentence.

    With `quote_sources` (a curated run's source texts), a banned word inside an attributed quotation of a listed source is not a hit: the
    episode reports the source's word, it does not use it. The quotation must occur in a source and the sentence must attribute it; a word in
    quotation marks that no source contains, or that nobody is credited with, is still a hit."""
    phrases = phrases if phrases is not None else load_banned_phrases()
    body = re.split(r"(?im)^#{1,3}\s*(?:references|further reading|hashtags|episode details)\s*$", description or "")[0]
    hits = []
    for where, text in (("script", script or ""), ("description", body)):
        for phrase in phrases:
            for m in _pattern(phrase).finditer(text):
                if quote_sources and _attributed_quote_span(text, m.start(), m.end(), quote_sources):
                    continue
                hits.append({"phrase": phrase, "matched": m.group(0), "where": where, "sentence": _sentence_around(text, m.start(), m.end())})
    return hits


def banned_feedback(hits: List[Dict[str, Any]], phrases: Optional[List[str]] = None) -> str:
    """Instructions for the next attempt: the offending sentences quoted back, and the full list."""
    phrases = phrases if phrases is not None else load_banned_phrases()
    seen, lines = set(), []
    for h in hits:
        key = (h["where"], h["sentence"])
        if key not in seen:
            seen.add(key)
            lines.append(f'{h["where"]}: "{h["sentence"]}" (uses "{h["matched"]}")')
    return ("\n\n**YOUR PREVIOUS SCRIPT WAS REJECTED because it used overstated or promotional wording:**\n- " + "\n- ".join(lines[:12]) +
            "\n\nRewrite those passages in plain, precise language that says only what the cited papers say. Do not use any of these words or "
            "phrases anywhere in the script or the description: " + ", ".join(f'"{p}"' for p in phrases) + ".\n")


def prompt_list(phrases: Optional[List[str]] = None) -> str:
    return ", ".join(f'"{p}"' for p in (phrases if phrases is not None else load_banned_phrases()))

# --- greetings and sign-offs ------------------------------------------------------------------------------------------------------
# The recorded opening and ending already name the programme, so a script that greets the listener says it twice. These are checked in
# the SCRIPT only, never in a description or a prompt: a prompt may legitimately quote one as an example of what not to write.
GREETING_PHRASES = (
    "welcome to", "welcome back", "i'm your host", "i am your host", "joining me today", "joining me is",
    "thanks for listening", "thank you for listening", "thanks for joining", "that's all for today",
    "until next time", "see you next time", "stay tuned", "in this episode", "on today's episode", "today we're discussing",
)


def greeting_hits(script: str, phrases: Optional[List[str]] = None) -> List[Dict[str, str]]:
    """Every greeting, show-name introduction or sign-off in a script. Each hit: phrase, matched, sentence."""
    out: List[Dict[str, str]] = []
    for phrase in (phrases if phrases is not None else GREETING_PHRASES):
        for m in _pattern(phrase).finditer(script or ""):
            out.append({"phrase": phrase, "matched": m.group(0), "sentence": _sentence_around(script, m.start(), m.end())})
    return out
