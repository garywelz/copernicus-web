"""Two source classes that are not papers (BULLETIN 057): a PUBLIC STATEMENT and a VERIFICATION RECORD.

  public_statement     an announcement by the person or people who made a claim, released outside any journal or preprint server: a PDF on a
                       personal site, an institute's page, a signed declaration. Not a paper, not peer reviewed.
  verification_record  a third party's statement that it checked an artefact - a Lean certification, a kernel re-check - tied to the listed
                       item it checked. It reports a check. It is not a review of a written proof and it is not peer review, and it never
                       upgrades the status of the claim it checked: that claim keeps its own status line, and the episode's own voice may
                       still not call it verified, proved or certified.

Both are confirmed the way a company release at a web address is (curated_web_release): a guarded fetch, HTTP 200, readable text, pinned by the
SHA-256 of the bytes and the fetch date, and re-checked by hash on release day. Two things differ, because these documents are not papers:

  * A statement often has no title of its own (Alpöge's remark.pdf has none). The producer gives a short descriptive title, and an ANCHOR - a
    phrase of at least 40 characters copied from the document - that must occur in the fetched text, so a wrong document is refused. When the
    title also occurs in the text the record says so (`title_in_document`); when it does not, the record says the title is the producer's.
  * The date is recorded together with the source that gives it ("the statement itself", or another listed source), because a document may not
    carry its own date. The fixed status line says where the date came from.

At least one author's surname must occur in the document or in its address. Nothing here calls a model or touches Firestore; the network layer and
the PDF reader are injectable, so this is tested offline.
"""
from __future__ import annotations

import re
from typing import Any, Callable, Dict, Optional, Sequence

import curated_sources as cs
import curated_web_release as cwr
from safe_fetch import FetchRefused, validate_url

EVIDENCE_CHARS = 40_000          # the whole statement is what the script and the provenance card are checked against; Sutherland's
                                 # verification pages run to 24,000 and 27,000 characters, and their caveats come last (2026-11-30)
MIN_ANCHOR, MAX_ANCHOR = 40, 300
MAX_DATE_SOURCE = 120
MAX_WHAT_CHECKED, MAX_CHECKED_BY = 200, 120
STATEMENT_DOCUMENT_ITSELF = "the statement itself"
_SENTENCE_END = re.compile(r"[.!?]")


def _refused(cls: str, url: str, reason: str, detail: str = "") -> Dict[str, Any]:
    return {"item_id": None, "input": (url or "")[:cs.MAX_ITEM_CHARS], "class": cls, "added_by": "gary",
            "confirmation": {"status": cs.REFUSED, "reason": reason, "detail": detail, "directories": []}, "approved": False}


def _surname(name: str) -> str:
    parts = [p for p in re.split(r"[\s.]+", (name or "").strip()) if p]
    return parts[-1] if parts else ""


def author_found(authors: Sequence[str], text: str, host: str) -> bool:
    """Whether one author's surname occurs in the document or in its address (accents, case and punctuation ignored)."""
    flat_text = " " + cs._norm_words(text) + " "
    flat_host = (host or "").lower().replace("-", "").replace(".", "")
    for a in authors:
        s = cs._norm_words(_surname(a))
        if len(s) >= 2 and (f" {s} " in flat_text or s.replace(" ", "") in flat_host):
            return True
    return False


async def confirm_statement(cls: str, url: str, title: str, authors: Sequence[str], date: str, date_source: str, anchor: str, *,
                            what_checked: str = "", checked_by: str = "", checks_item_id: str = "", undated: bool = False, fetch=None,
                            pdf_reader: Optional[Callable[[bytes], str]] = None) -> Dict[str, Any]:
    """A confirmed item of class `cls` (public_statement or verification_record), or a refused entry. Raises
    curated_web_release.WebReleaseUnavailable when the address cannot be reached (nothing is known; the route answers 503)."""
    if cls not in cs.STATEMENT_CLASSES:
        raise ValueError(f"not a statement class: {cls}")
    url, title = (url or "").strip(), (title or "").strip()
    date_source, anchor = " ".join((date_source or "").split()), " ".join((anchor or "").split())
    if not url.lower().startswith("https://"):
        return _refused(cls, url, "not_https", "a statement is pinned only at an https address")
    try:
        validate_url(url)
    except FetchRefused as e:
        return _refused(cls, url, "bad_address", e.reason)
    if not title or len(title) > 300:
        return _refused(cls, url, "bad_title", "a short descriptive title is required (at most 300 characters)")
    authors = [a.strip() for a in (authors or []) if isinstance(a, str) and a.strip()]
    if not authors or len(authors) > 5 or any(len(a) > 120 for a in authors):
        return _refused(cls, url, "bad_authors", "one to five authors (a person or a body), each at most 120 characters")
    if not cs._DATE.match(date or "") or not cs._real_date(date):
        return _refused(cls, url, "bad_date", "the date must be a real date: YYYY, YYYY-MM or YYYY-MM-DD")
    if undated:
        if cls != cs.PUBLIC_STATEMENT:
            return _refused(cls, url, "undated_record", "only a public statement may be undated; a verification record names its date")
        date_source = date_source or "the day it was read"      # `date` is then the day the page was read
    if not date_source or len(date_source) > MAX_DATE_SOURCE:
        return _refused(cls, url, "bad_date_source", f"say which source gives the date ('{STATEMENT_DOCUMENT_ITSELF}' or a listed source), "
                                                     f"at most {MAX_DATE_SOURCE} characters")
    if _SENTENCE_END.search(date_source):
        return _refused(cls, url, "bad_date_source", "the date source sits inside a spoken sentence: no full stops, question or exclamation marks")
    if not (MIN_ANCHOR <= len(anchor) <= MAX_ANCHOR):
        return _refused(cls, url, "bad_anchor", f"the anchor is a phrase of {MIN_ANCHOR} to {MAX_ANCHOR} characters copied from the document")
    if cls == cs.VERIFICATION_RECORD:
        what_checked, checked_by = " ".join((what_checked or "").split()), " ".join((checked_by or "").split())
        if not what_checked or len(what_checked) > MAX_WHAT_CHECKED:
            return _refused(cls, url, "bad_what_checked", f"say what was checked, at most {MAX_WHAT_CHECKED} characters")
        if not checked_by or len(checked_by) > MAX_CHECKED_BY:
            return _refused(cls, url, "bad_checked_by", f"say who checked it, at most {MAX_CHECKED_BY} characters")
        if _SENTENCE_END.search(what_checked) or _SENTENCE_END.search(checked_by):
            return _refused(cls, url, "bad_status_text", "what was checked and who checked it sit inside the spoken status line: no full stops, "
                                                         "question or exclamation marks (write 'version 4 point 33' or leave the version out)")
        if not (checks_item_id or "").strip():
            return _refused(cls, url, "bad_checks_item", "a verification record names the listed item it checked")

    try:
        res = await cwr.fetch_release(url, fetch)
    except FetchRefused as e:
        return _refused(cls, url, f"fetch_refused:{e.reason}", e.detail)
    if res.status != 200:
        return _refused(cls, url, f"http_{res.status}", "the address did not answer 200")
    if not res.body:
        return _refused(cls, url, "empty", "the address returned nothing")
    ctype = res.headers.get("content-type", "")
    try:
        text = cwr.extract_text(res.body, ctype, pdf_reader)
    except ValueError as e:
        msg = str(e)
        return _refused(cls, url, msg if msg.startswith("unsupported_content_type") else "text_not_readable", msg)
    if len(text) < cwr.MIN_TEXT_CHARS:
        return _refused(cls, url, "no_readable_text", f"only {len(text)} readable characters (a scanned or image-only PDF cannot be used)")
    if not cs.text_contains(text, anchor):
        return _refused(cls, url, "anchor_not_in_document", "the anchor phrase does not occur in the fetched document")
    host = (validate_url(res.final_url)[1] or "").lower()
    if not author_found(authors, text, host):
        return _refused(cls, url, "author_not_found", "no author's surname occurs in the document or in its address")

    sha, fetched_at = cwr.sha256_hex(res.body), cwr._now()
    identifiers = {"statement_url": url}
    conf = {"status": cs.CONFIRMED, "source_class": cls, "registry": cls, "url": url, "final_url": res.final_url, "sha256": sha,
            "bytes": len(res.body), "content_type": ctype.split(";")[0].strip().lower(), "fetched_at": fetched_at, "confirmed_at": fetched_at,
            "title": title, "title_in_document": cwr.title_in_text(title, text), "authors": list(authors), "date": date,
            "date_source": date_source, "anchor": anchor, **({"undated": True} if undated else {})}
    if cls == cs.VERIFICATION_RECORD:
        conf.update({"checks_item_id": checks_item_id.strip(), "what_checked": what_checked, "checked_by": checked_by})
    return {"item_id": cs.item_id(identifiers), "input": url[:cs.MAX_ITEM_CHARS], "class": cls, "added_by": "gary",
            "identifiers": identifiers, "title": title, "authors": list(authors), "year": int(date[:4]), "venue": None, "url": url,
            "evidence_text": text[:EVIDENCE_CHARS], "confirmation": conf, "relevance_score": None, "approved": True, "date": date,
            "status_basis": {"statement": True, "url": url, "sha256": sha, "fetched_at": fetched_at}}


def is_statement(item: Dict[str, Any]) -> bool:
    return item.get("class") in cs.STATEMENT_CLASSES


def checked_item_ids(items: Sequence[Dict[str, Any]]) -> Dict[str, str]:
    """verification record item id -> the item id it checked."""
    return {i["item_id"]: (i.get("confirmation") or {}).get("checks_item_id") for i in items if i.get("class") == cs.VERIFICATION_RECORD}
