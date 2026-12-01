"""The review packet Gary reads for each voiced episode: title, tier, the status lines as the script says them, the provenance card, and ONLY the
flagged and high-risk sentences, each next to its evidence.

A sentence is in the packet when the hostile referee objected to it, or when it carries one of the risks a listener would rely on:
  number      a number (checked against the sources by review_gates, shown here so Gary sees each one against its source)
  ai_claim    an AI system or a company with a provenance verb: posed, found, discovered, verified, formalized, designed by, credited to
  status      a status word: peer review, verified, proved, certified, formalized, preprint, withdrawn
  quotation   words in quotation marks
  secondhand  a report of a report ("as X reports", "according to")
Every other sentence passed every check and is left out, so the packet stays short.

Evidence is the passage of the source the sentence credits (or, when it credits none, the source that shares most words with it): the window
of the source's text that shares most words with the sentence. Excerpts of a transcribed passage or of pasted commentary are private: the packet
built for the job record carries pointers only (`with_text=False`); the admin route builds it with the text for Gary. Nothing here calls a model.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence

import curated_checks as cc
import curated_sources as cs

WINDOW_WORDS = 60
_AI = re.compile(r"\b(?:AI|A\.I\.|artificial intelligence|Claude|Anthropic|OpenAI|Google|DeepMind|Gemini|GPT[\w.-]*|language models?|LLMs?|"
                 r"agents?|multi-agent|co-?scientist|model(?:s)? (?:found|wrote|proposed|discovered)|neural network|deep learning|machine learning)\b", re.I)
# The flag is for claims about who did what (Gary, 2026-12-01): an AI or company term alone matched nearly every sentence of an AI-discovery
# episode (60 of 77 in pilot 3's packet).
_PROVENANCE = re.compile(r"\b(?:posed|found|discovered|verified|formali[sz]ed|designed by|credited to)\b", re.I)
_STATUS = re.compile(r"\bpeer[- ]review\w*|\bverif\w+|\bprov(?:ed|en|es)\b|\bcertif\w+|\bformali[sz]\w*|\bmachine[- ]checked|\bpre-?prints?\b|"
                     r"\bwithdr(?:awn|ew|awal)\b|\bretract\w*|\brefereed\b|\bLean\b", re.I)
_QUOTE = re.compile(r"[“\"][^”\"]{3,}[”\"]")
_SECONDHAND = re.compile(r"\bas (?:[A-Z][\w'’.\-]*\s*){1,4}(?:reports?|writes?|puts? it|notes?|says?)\b|\baccording to\b|\bas quoted\b", re.I)
_STOP = {"the", "and", "that", "this", "with", "from", "which", "their", "they", "have", "been", "were", "what", "into", "about", "also"}


def risks(sentence: str, run) -> List[str]:
    import review_gates
    out = []
    nums = [n for n in review_gates.numbers_in(sentence)
            if re.search(r"\d", n[0]) or n[2] or n[1].denominator != 1 or n[1] > review_gates.SMALL_EXEMPT]
    if nums:
        out.append("number")
    if _AI.search(sentence) and _PROVENANCE.search(sentence):
        out.append("ai_claim")
    if _STATUS.search(sentence):
        out.append("status")
    if _QUOTE.search(sentence):
        out.append("quotation")
    if _SECONDHAND.search(sentence):
        out.append("secondhand")
    return out


def _content(text: str) -> List[str]:
    return [w for w in cc.words(text) if len(w) > 3 and w not in _STOP]


def best_window(source_text: str, sentence: str, n: int = WINDOW_WORDS) -> (str, int):
    """The run of `n` words of the source that shares most content words with the sentence, and that overlap."""
    words = (source_text or "").split()
    if not words:
        return "", 0
    want = set(_content(sentence))
    best, score = 0, -1
    for start in range(0, max(1, len(words) - n + 1), max(1, n // 4)):
        s = len(want & set(_content(" ".join(words[start:start + n]))))
        if s > score:
            best, score = start, s
    return " ".join(words[best:best + n]), max(score, 0)


def _private(item: Dict[str, Any]) -> bool:
    from curated_mode import PASSAGE_KEY
    return item.get("class") == cs.COMMENTARY or bool(item.get(PASSAGE_KEY)) or cs.has_passage(item)


def evidence(sentence: str, run, with_text: bool) -> List[Dict[str, Any]]:
    from curated_mode import sentence_credits_item
    texts = run.source_texts()
    credited = [i for i in run.items if sentence_credits_item(sentence, i)]
    pool = credited or run.items
    rows = []
    for i in pool:
        excerpt, score = best_window(texts.get(i["item_id"], ""), sentence)
        rows.append((score, i, excerpt))
    rows.sort(key=lambda r: -r[0])
    keep = rows if credited else rows[:1]
    out = []
    for score, i, excerpt in keep[:2]:
        row = {"pid": run.pids[i["item_id"]], "item_id": i["item_id"], "class": i["class"], "title": i.get("title"), "credited": bool(credited),
               "shared_words": score, "private": _private(i)}
        if with_text or not row["private"]:
            row["excerpt"] = excerpt
        out.append(row)
    return out


def build(run, title: str, script: str, referee: Optional[Dict[str, Any]] = None, card: Optional[Dict[str, Any]] = None,
          tier: Optional[Dict[str, Any]] = None, checks: Optional[Dict[str, Any]] = None, with_text: bool = True,
          episode_id: str = "", job_id: str = "") -> Dict[str, Any]:
    import provenance
    import review_gates
    import status_sentences
    sentences = cc.split_sentences(cc.dialogue_text(script))
    objections = {(" ".join(re.findall(r"[a-z0-9]+", o["sentence"].lower()))): o for o in (referee or {}).get("objections") or []}
    rows = []
    for s in sentences:
        flat = " ".join(re.findall(r"[a-z0-9]+", s.lower()))
        obj = next((o for k, o in objections.items() if k and (k in flat or flat in k)), None)
        why = risks(s, run)
        if obj:
            why = ["referee_agreed" if obj.get("agreed") else "referee"] + why
        if why:
            rows.append({"sentence": s, "reasons": why, "referee": obj, "evidence": evidence(s, run, with_text)})
    status_rows = []
    for r in status_sentences.required(run):
        found = next((s for s in sentences if status_sentences._flat(r["clause"]) in status_sentences._flat(s)), None)
        status_rows.append({"pid": r["pid"], "required": r["sentence"], "as_said": found})
    return {"episode_id": episode_id, "job_id": job_id, "title": title, "tier": tier or review_gates.tier_of(run.items),
            "title_checks": review_gates.check_title_status(title, run), "status_lines": status_rows,
            "provenance": ({"card": card, "paragraph": provenance.paragraph(card, run.items, run.pids)} if card else None),
            "referee": {k: v for k, v in (referee or {}).items() if k != "objections"} if referee else None,
            "sentences": rows, "sentences_total": len(sentences), "checks": checks or {}, "with_text": with_text}


def markdown(packet: Dict[str, Any]) -> str:
    """The packet as Gary reads it."""
    t = packet.get("tier") or {}
    lines = [f"# Review packet: {packet.get('title')}", "",
             f"Episode `{packet.get('episode_id') or '-'}` · job `{packet.get('job_id') or '-'}` · **Tier {t.get('tier', '?')}**"
             + (f" ({'; '.join(t.get('reasons') or [])})" if t.get("reasons") else ""), ""]
    if packet.get("title_checks"):
        lines += ["**Title check:** " + " ".join(v["message"] for v in packet["title_checks"]), ""]
    lines += ["## Status lines", ""]
    for r in packet.get("status_lines") or []:
        lines.append(f"- {r['pid']}: {'said' if r['as_said'] else '**NOT SAID**'} — {r['as_said'] or r['required']}")
    lines += ["", "## Provenance", ""]
    lines += [packet["provenance"]["paragraph"]] if packet.get("provenance") else ["No provenance card is stored for this list."]
    ref = packet.get("referee") or {}
    lines += ["", "## Flagged and high-risk sentences", "",
              f"{len(packet.get('sentences') or [])} of {packet.get('sentences_total')} sentences. Referee: {', '.join(ref.get('members') or []) or 'not run'}"
              + (f"; {ref.get('agreed')} agreed objection(s)" if ref else "") + (f"; errors: {ref.get('errors')}" if ref.get("errors") else ""), ""]
    for n, r in enumerate(packet.get("sentences") or [], start=1):
        lines.append(f"**{n}. [{', '.join(r['reasons'])}]** {r['sentence']}")
        if r.get("referee"):
            for m, why in (r["referee"].get("reasons") or {}).items():
                lines.append(f"   - referee {m} ({', '.join(r['referee'].get('kinds') or [])}): {why}")
        for e in r["evidence"]:
            ex = e.get("excerpt")
            lines.append(f"   - evidence {e['pid']} ({e['class'].replace('_', ' ')}{', private' if e['private'] else ''}): "
                         + (f"“{ex}”" if ex else "excerpt withheld (private text)"))
        lines.append("")
    return "\n".join(lines)
