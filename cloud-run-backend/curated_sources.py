"""Curated source lists (curated-sources design §2 and §3): classes, intake parsing, confirmation, the minimum rule and the list hash.

A source list is what Gary approves before anything is generated. Each item has one class, assigned by code from evidence:

  peer_reviewed   a DOI or PMID whose registry record is a journal article (Crossref "journal-article") or a PubMed record
  preprint        an arXiv id (with its version), a Crossref "posted-content" record (bioRxiv, medRxiv ...), or a DataCite record
                  (arXiv DOIs; Zenodo records of a publication type)
  company_release a manuscript of github.com/openai/math at a recorded commit (openai_math_index), or a company release at a stable https
                  address pinned by the SHA-256 of the fetched bytes (curated_web_release)
  scholarly_chapter a chapter in a scholarly book: a DOI whose Crossref record is a book chapter or another part of a book, or a stable
                  identifier (a JSTOR stable number, a handle, an ISBN) with the passage Gary attached, pinned by its hash (curated_chapter)
  public_statement an announcement by the person or people who made a claim, released outside any journal or preprint server (a PDF
                  on a personal site, an institute's page), confirmed by a guarded fetch and pinned by the SHA-256 of the bytes
                  (curated_statement). Not a paper and not peer reviewed; its date is recorded with the source that gives it
  verification_record a third party's statement that it checked an artefact (a Lean certification, say), pinned the same way and tied to
                  the listed item it checked. It reports a check; it never upgrades the status of the claim it checked (BULLETIN 057)
  commentary      any other web address; it can only be retrieved, never confirmed, and retrieval is not built yet (C4), so an
                  item of this class is held as pending and blocks approval until Gary removes it

Confirmation reuses the existing registry confirmation (paper_confirmation) unchanged; nothing is taken from a model. A confirmation
that fails is refused with its reason and cannot be overridden. Nothing in this module touches Firestore or the network except through
the injected functions, so it is tested offline.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import urlparse

import paper_confirmation as pc
import curated_chapter as cch
import openai_math_index as omi
import openai_math_status as oms

PEER_REVIEWED, PREPRINT, COMPANY_RELEASE, COMMENTARY = "peer_reviewed", "preprint", "company_release", "commentary"
SCHOLARLY_CHAPTER = "scholarly_chapter"
PUBLIC_STATEMENT, VERIFICATION_RECORD = "public_statement", "verification_record"
STATEMENT_CLASSES = (PUBLIC_STATEMENT, VERIFICATION_RECORD)      # pinned web documents that are not papers; every list holding one is Tier 2
CLASSES = (PEER_REVIEWED, PREPRINT, COMPANY_RELEASE, SCHOLARLY_CHAPTER, PUBLIC_STATEMENT, VERIFICATION_RECORD, COMMENTARY)

MIN_NON_COMMENTARY = 3        # design §2.1, decision Q1: commentary never counts toward it
MAX_ITEMS_PER_LIST = 60
MAX_ITEMS_PER_REQUEST = 40
MAX_ITEM_CHARS = 500

CONFIRMED, REFUSED, PENDING = "confirmed", "refused", "pending"

_ARXIV_BARE = re.compile(r"^(?:arxiv:\s*)?(\d{4}\.\d{4,5})(v\d+)?$", re.I)
_ARXIV_OLD_URL = re.compile(r"arxiv\.org/(?:abs|pdf)/", re.I)
_DOI_BARE = re.compile(r"^(?:doi:\s*)?(10\.\d{4,9}/\S+)$", re.I)
_PMID_BARE = re.compile(r"^(?:pmid:?\s*)?(\d{5,9})$", re.I)


@dataclass
class Parsed:
    kind: str            # arxiv | doi | pmid | repo | url | invalid
    raw: str
    ids_url: str = ""    # what to hand the registry confirmation as the address
    ids_doi: str = ""
    repo_kind: str = ""  # family | path (kind == repo)
    repo_value: str = ""
    reason: str = ""     # for kind == invalid


def parse_item(raw: Any) -> Parsed:
    """Classify one pasted item by its shape alone (no network)."""
    if not isinstance(raw, str):
        return Parsed("invalid", str(raw)[:50], reason="not_text")
    s = raw.strip()
    if not s:
        return Parsed("invalid", "", reason="empty")
    if len(s) > MAX_ITEM_CHARS:
        return Parsed("invalid", s[:50], reason="too_long")
    if omi.is_repo_reference(s):
        try:
            kind, value = omi.parse_reference(s)
        except ValueError as e:
            return Parsed("invalid", s, reason=str(e))
        return Parsed("repo", s, repo_kind=kind, repo_value=value)
    m = _ARXIV_BARE.match(s)
    if m:
        return Parsed("arxiv", s, ids_url=f"https://arxiv.org/abs/{m.group(1)}{m.group(2) or ''}")
    low = s.lower()
    if low.startswith(("http://", "https://")):
        ids = pc.ids_from_fields(s, None)
        if ids.get("arxiv"):
            return Parsed("arxiv", s, ids_url=f"https://arxiv.org/abs/{ids['arxiv']}{ids.get('arxiv_version') or ''}")
        if ids.get("pmid") and ("pubmed" in low or "ncbi.nlm.nih.gov" in low):
            return Parsed("pmid", s, ids_url=f"https://pubmed.ncbi.nlm.nih.gov/{ids['pmid']}/")
        if re.match(r"^https?://(dx\.)?doi\.org/", low) and ids.get("doi"):
            return Parsed("doi", s, ids_doi=ids["doi"])
        return Parsed("url", s)
    m = _DOI_BARE.match(s)
    if m:
        doi = pc.normalize_doi(m.group(1))
        return Parsed("doi", s, ids_doi=doi) if doi else Parsed("invalid", s, reason="bad_doi")
    m = _PMID_BARE.match(s)
    if m:
        return Parsed("pmid", s, ids_url=f"https://pubmed.ncbi.nlm.nih.gov/{m.group(1)}/")
    return Parsed("invalid", s[:80], reason="not_recognised")


# --- classes -------------------------------------------------------------------------------------------------------
def class_from_record(c: "pc.ConfirmedPaper") -> Tuple[Optional[str], Optional[str]]:
    """(class, None) from a registry confirmation, or (None, refusal reason) when the record's type is not one the design supports.

    arXiv records are preprints; PubMed records are peer reviewed; a Crossref record is peer reviewed only if it is a journal
    article and a preprint only if it is posted content; a DataCite record (arXiv DOIs, Zenodo publication types) is a preprint:
    a repository record is never presented as peer reviewed."""
    reg = c.registry
    if reg == "arxiv":
        return PREPRINT, None
    if reg == "pubmed":
        return PEER_REVIEWED, None
    if reg == "crossref":
        t = (c.record_type or "").lower()
        if t == "journal-article":
            return PEER_REVIEWED, None
        if t == "posted-content":
            return PREPRINT, None
        # A book chapter and the other parts of a scholarly book are a class of their own: editorially reviewed and published, but not a
        # peer-reviewed journal article, and the script must say which it is.
        if cch.is_book_record(t):
            return SCHOLARLY_CHAPTER, None
        return None, f"unsupported_record_type:{t or 'unknown'}"
    if reg == "datacite":
        return PREPRINT, None
    return None, f"unsupported_registry:{reg}"


def allowed_class_overrides(item: Dict[str, Any]) -> List[str]:
    """Classes Gary may change an item to. Only toward LESS assurance: a peer-reviewed record may be labelled a preprint. Nothing
    raises a class, and a failed confirmation can never be overridden (design §3.2). Widening this is Gary's decision."""
    if item.get("confirmation", {}).get("status") != CONFIRMED:
        return []
    return [PREPRINT] if item.get("class") == PEER_REVIEWED else []


# --- confirming one item -------------------------------------------------------------------------------------------
def item_key(identifiers: Dict[str, Any]) -> str:
    """A stable text key for an item's identity (what makes two entries 'the same source')."""
    if identifiers.get("repo"):
        return f"{identifiers['repo']}@{identifiers['commit']}:{identifiers['path']}"
    if identifiers.get("release_url"):
        return "release_url:" + identifiers["release_url"]
    if identifiers.get("statement_url"):
        return "statement_url:" + identifiers["statement_url"]
    if identifiers.get("commentary"):
        return "commentary:" + identifiers["commentary"]
    if identifiers.get("chapter"):
        return "chapter:" + identifiers["chapter"]
    ids = identifiers
    if ids.get("arxiv"):
        return "arxiv:" + ids["arxiv"] + (ids.get("arxiv_version") or "")
    if ids.get("pmid"):
        return "pmid:" + ids["pmid"]
    if ids.get("doi"):
        return "doi:" + ids["doi"]
    return "url:" + (ids.get("url") or "")


def item_id(identifiers: Dict[str, Any]) -> str:
    return hashlib.sha256(item_key(identifiers).encode()).hexdigest()[:12]


def _refused(parsed: Parsed, reason: str, detail: str = "", directories: Optional[List[str]] = None, cls: Optional[str] = None) -> Dict[str, Any]:
    return {"item_id": None, "input": parsed.raw[:MAX_ITEM_CHARS], "class": cls, "added_by": "gary",
            "confirmation": {"status": REFUSED, "reason": reason, "detail": detail, "directories": directories or []}, "approved": False}


def _registry_item(c: "pc.ConfirmedPaper", cls: str, parsed: Parsed) -> Dict[str, Any]:
    c.source_class = cls
    ids = {k: v for k, v in c.ids.items() if v}
    identifiers = dict(ids)
    return {"item_id": item_id(identifiers), "input": parsed.raw[:MAX_ITEM_CHARS], "class": cls, "added_by": "gary",
            "identifiers": identifiers, "title": c.title, "authors": list(c.authors), "year": c.year, "venue": c.venue, "url": c.url,
            "evidence_text": c.abstract, "confirmation": {"status": CONFIRMED, **c.to_dict()}, "relevance_score": None, "approved": True}


def _repo_item(conf: Dict[str, Any], parsed: Parsed, status: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    identifiers = {"repo": conf["repo"], "commit": conf["commit"], "path": conf["path"], "family": conf["family"]}
    item = {"item_id": item_id(identifiers), "input": parsed.raw[:MAX_ITEM_CHARS], "class": COMPANY_RELEASE, "added_by": "gary",
            "identifiers": identifiers, "title": conf["title"], "authors": list(conf["authors"]), "year": conf["year"], "venue": None,
            "url": conf["url"], "evidence_text": conf["abstract"], "confirmation": dict(conf), "relevance_score": None, "approved": True}
    if status is not None:                       # result status from the pinned commit (design §4), per manuscript
        item["result_status"], item["status_basis"] = status["status"], status["basis"]
    return item


async def confirm_registry_item(parsed: Parsed, http_get=None, supplied_abstracts: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Confirm an arXiv id, DOI or PMID against its registry (the existing confirmation) and assign its class.
    Raises pc.RegistryUnavailable when a registry cannot be reached."""
    class _S:
        pass
    s = _S()
    s.title, s.url, s.doi, s.publication_date = "", parsed.ids_url, parsed.ids_doi or None, None
    res = await pc.confirm_sources([s], http_get=http_get, max_papers=1, supplied_abstracts=supplied_abstracts)
    if not res.confirmed:
        reason = res.dropped[0].reason if res.dropped else "not_found"
        return _refused(parsed, reason)
    c = res.confirmed[0]
    cls, why = class_from_record(c)
    if cls is None:
        return _refused(parsed, why or "unsupported")
    return _registry_item(c, cls, parsed)


SUPPLIED_ABSTRACT_MIN, SUPPLIED_ABSTRACT_MAX = 150, 4000
ABSTRACT_SUPPLIED_LABEL = "abstract supplied by the producer"


async def confirm_with_supplied_abstract(doi: Any, abstract: str, abstract_url: str, http_get=None) -> Dict[str, Any]:
    """A peer-reviewed journal article whose Crossref record has NO abstract, confirmed against Crossref as usual, with the paper's own published
    abstract as the producer pasted it from the publisher's page. The abstract is stored with its SHA-256 and the page address, the item is labelled
    "abstract supplied by the producer", and from then on it is checked exactly like a registry abstract. Refused when the registry already has an
    abstract (use the ordinary route), when the identifier is not a DOI, or when the record is not a journal article. Raises pc.RegistryUnavailable."""
    parsed = parse_item(doi)
    if parsed.kind != "doi":
        return _refused(parsed, "supplied_abstract_needs_a_doi", "only a DOI whose Crossref record has no abstract takes a supplied abstract")
    text = " ".join((abstract or "").split())
    if _CONTROL.search(abstract or "") or not (SUPPLIED_ABSTRACT_MIN <= len(text) <= SUPPLIED_ABSTRACT_MAX):
        return _refused(parsed, "supplied_abstract_length", f"the abstract must be {SUPPLIED_ABSTRACT_MIN} to {SUPPLIED_ABSTRACT_MAX} characters of plain text")
    page = urlparse((abstract_url or "").strip())
    if page.scheme != "https" or not page.netloc or "." not in page.netloc:
        return _refused(parsed, "supplied_abstract_page", "give the https address of the publisher's page the abstract was copied from")
    item = await confirm_registry_item(parsed, http_get=http_get, supplied_abstracts={parsed.ids_doi.lower(): text})
    if item["confirmation"]["status"] != CONFIRMED:
        return item
    if item["confirmation"].get("abstract_source") != "producer_supplied":
        return _refused(parsed, "registry_has_abstract", "the registry already has an abstract for this paper; add it by its DOI the ordinary way", cls=item["class"])
    if item["class"] != PEER_REVIEWED:
        return _refused(parsed, "supplied_abstract_needs_a_journal_article", f"the record is classed {item['class']}", cls=item["class"])
    sha = hashlib.sha256(text.encode()).hexdigest()
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    item["confirmation"].update({"abstract_sha256": sha, "abstract_source_url": page.geturl(), "abstract_supplied_at": at})
    item["limits"] = [{"type": "abstract_supplied", "label": ABSTRACT_SUPPLIED_LABEL, "url": page.geturl(), "sha256": sha, "at": at}]
    return item


async def confirm_repo_items(parsed: Parsed, commit: str, fetch=None) -> List[Dict[str, Any]]:
    """Items for a repository reference at the pinned commit: one per manuscript (a family expands to its standing manuscripts),
    or a single refusal. Raises omi.RepoUnavailable when the repository cannot be read."""
    index = await omi.load_index(commit, fetch=fetch)
    manuscripts, refusal = omi.resolve(index, parsed.repo_kind, parsed.repo_value)
    if refusal and refusal.reason == "not_a_standing_manuscript" and parsed.repo_kind == "path":
        # not in the map: a WITHDRAWN manuscript may still be used as content (design §4.2); an older edition or an unknown name may not
        conf, why = await oms.withdrawn_manuscript(commit, parsed.repo_value, fetch=fetch)
        if conf is None:
            return [_refused(parsed, why.reason, why.detail, None, COMPANY_RELEASE)]
        return [_repo_item(conf, parsed, {"status": oms.STATUS_WITHDRAWN, "basis": {"commit": commit, "withdrawal_notice": True,
                                                                                    "withdrawal": conf["withdrawal"]}})]
    if refusal:
        return [_refused(parsed, refusal.reason, refusal.detail, refusal.directories, COMPANY_RELEASE)]
    out = []
    for ms in manuscripts:
        conf, refusal = await omi.confirm_manuscript(ms, commit, fetch=fetch)
        if refusal:
            out.append(_refused(Parsed("repo", f"preprints/{ms.dir}"), refusal.reason, refusal.detail, None, COMPANY_RELEASE))
        else:
            out.append(_repo_item(conf, parsed, await oms.compute_status(commit, ms.dir, fetch=fetch)))
    return out


async def confirm_pasted(raw: Any, commit: str, http_get=None, fetch=None) -> List[Dict[str, Any]]:
    """Everything one pasted item turns into: confirmed items, refused entries, or a pending commentary item."""
    parsed = parse_item(raw)
    if parsed.kind == "invalid":
        return [_refused(parsed, parsed.reason)]
    if parsed.kind == "repo":
        return await confirm_repo_items(parsed, commit, fetch=fetch)
    if parsed.kind in ("arxiv", "doi", "pmid"):
        return [await confirm_registry_item(parsed, http_get=http_get)]
    # any other address: commentary, which can only be retrieved; retrieval is built in C4
    identifiers = {"url": parsed.raw}
    return [{"item_id": item_id(identifiers), "input": parsed.raw[:MAX_ITEM_CHARS], "class": COMMENTARY, "added_by": "gary",
             "identifiers": identifiers, "title": None, "authors": [], "year": None, "venue": None, "url": parsed.raw,
             "evidence_text": None, "confirmation": {"status": PENDING, "reason": "commentary_retrieval_not_built",
                                                     "detail": "commentary is retrieved in a later build step; remove it or wait"},
             "relevance_score": None, "approved": False}]


# --- commentary: pasted text (design §5; paste-only, no automated fetch) ------------------------------------------------------------
COMMENTARY_TEXT_MIN, COMMENTARY_TEXT_MAX = 200, 20000
FETCH_REFUSED_REASONS = ("robots_disallow", "http_error", "timeout", "blocked", "paywall")
_DATE = re.compile(r"^\d{4}(?:-\d{2}(?:-\d{2})?)?$")
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _real_date(d: str) -> bool:
    try:
        datetime.strptime(d, {4: "%Y", 7: "%Y-%m", 10: "%Y-%m-%d"}[len(d)])
        return True
    except (ValueError, KeyError):
        return False


class CommentaryError(ValueError):
    """The pasted commentary cannot be used; the message says why."""


def _norm_words(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode("ascii").lower().replace("\u2019", "'")
    return " ".join(re.findall(r"[a-z0-9]+(?:'[a-z]+)?", t))


def text_contains(text: str, quote: str) -> bool:
    """Whether `quote` occurs in `text`, ignoring case, punctuation and accents."""
    q = _norm_words(quote)
    return bool(q) and q in _norm_words(text)


def build_commentary_item(title: str, outlet: str, authors, date: str, text: str, url=None, fetch_refused=None, approved_quotes=()) -> Tuple[Dict[str, Any], str]:
    """A commentary item from text the producer pasted. The returned item holds NO text: only its hash and length (the text goes to the private
    store, and `evidence_text` is filled in memory at generation time). Raises CommentaryError."""
    title, outlet = (title or "").strip(), (outlet or "").strip()
    if not title or len(title) > 300:
        raise CommentaryError("the title is required (at most 300 characters)")
    if not outlet or len(outlet) > 120:
        raise CommentaryError("the outlet is required (at most 120 characters)")
    authors = [a.strip() for a in (authors or []) if isinstance(a, str) and a.strip()]
    if len(authors) > 5 or any(len(a) > 120 for a in authors):
        raise CommentaryError("at most five authors, each at most 120 characters")
    if not _DATE.match(date or "") or not _real_date(date):
        raise CommentaryError("the date must be a real date: YYYY, YYYY-MM or YYYY-MM-DD")
    if not isinstance(text, str) or _CONTROL.search(text):
        raise CommentaryError("the text must be plain text without control characters")
    text = text.replace("\r\n", "\n").strip()
    if not (COMMENTARY_TEXT_MIN <= len(text) <= COMMENTARY_TEXT_MAX):
        raise CommentaryError(f"the pasted text must be {COMMENTARY_TEXT_MIN} to {COMMENTARY_TEXT_MAX} characters (an excerpt is enough)")
    if url:
        from safe_fetch import FetchRefused, validate_url
        try:
            validate_url(url)          # the address is only recorded, never fetched; it must still be an ordinary public web address
        except FetchRefused as e:
            raise CommentaryError(f"the address is not an ordinary web address ({e.reason})")
    if fetch_refused is not None and fetch_refused not in FETCH_REFUSED_REASONS:
        raise CommentaryError("fetch_refused must be one of: " + ", ".join(FETCH_REFUSED_REASONS))
    quotes = [q.strip() for q in (approved_quotes or []) if isinstance(q, str) and q.strip()]
    if len(quotes) > 5 or any(not (20 <= len(q) <= 300) for q in quotes):
        raise CommentaryError("at most five approved quotations, each 20 to 300 characters")
    for q in quotes:
        if not text_contains(text, q):
            raise CommentaryError("an approved quotation does not occur in the pasted text")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    identifiers = {"url": url} if url else {"commentary": hashlib.sha256(f"{outlet}|{title}|{date}".encode()).hexdigest()[:16]}
    limits = [{"type": "fetch_refused", "reason": fetch_refused, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}] if fetch_refused else []
    return {"item_id": item_id(identifiers), "input": (url or title)[:MAX_ITEM_CHARS], "class": COMMENTARY, "added_by": "gary", "identifiers": identifiers,
            "title": title, "authors": authors, "year": int(date[:4]), "venue": outlet, "url": url or "", "evidence_text": None, "text_sha256": sha,
            "text_chars": len(text), "approved_quotes": quotes, "limits": limits, "date": date,
            "confirmation": {"status": CONFIRMED, "mode": "pasted", "confirmed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
            "relevance_score": None, "approved": True}, text


# --- the list ----------------------------------------------------------------------------------------------------------
def approved_items(items: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [i for i in items if i.get("approved") and i.get("confirmation", {}).get("status") == CONFIRMED]


PASSAGE_MIN, PASSAGE_MAX = 200, 40_000
PASSAGE_SUPPLIED_LABEL = "passage transcribed by the producer"
PASSAGE_SOURCE = "producer_transcribed"


def has_passage(item: Dict[str, Any]) -> bool:
    """Whether an item carries a passage the producer transcribed (held privately, pinned by its hash): a journal article printed without
    an abstract, evidenced by the passage alone, or a registry item with an abstract that also carries passages from its full text."""
    return bool((item.get("passage") or {}).get("sha256"))


PASSAGE_ATTACHABLE = (PEER_REVIEWED, PREPRINT)


class PassageRefused(Exception):
    """A passage cannot be attached to an item. The reason is a fixed code, safe to log; the detail says why in words."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}{f': {detail}' if detail else ''}")
        self.reason, self.detail = reason, detail


def passage_for_item(item: Dict[str, Any], passage: str, source_note: str = "") -> Dict[str, Any]:
    """The record of a passage attached to a registry item that already has its abstract - a preprint such as an arXiv posting, or a
    journal article whose registry holds an abstract - or raise PassageRefused. Nothing is changed; the caller applies the record.

    An abstract states what a paper claims; it rarely carries the paper's account of other people's work, which is often what an episode
    needs (a survey's account of a debate, say). The rules are those of a passage that stands alone: it must contain the item's title as
    its registry records it, it is pinned by its SHA-256 and enters the list hash, and the caller stores it privately. The item's class is
    unchanged - a preprint stays a preprint - and the abstract stays where it is; at a run the passage is added after it."""
    if item.get("class") not in PASSAGE_ATTACHABLE:
        raise PassageRefused("passage_class", f"a passage attaches to a peer-reviewed article or a preprint, not to {item.get('class')}")
    if (item.get("confirmation") or {}).get("status") != CONFIRMED:
        raise PassageRefused("item_not_confirmed")
    if has_passage(item):
        raise PassageRefused("passage_already_attached", "clear the attached passage first to replace it")
    if not (item.get("evidence_text") or "").strip():
        raise PassageRefused("item_has_no_abstract", "an article with no abstract is added with its passage (items-with-passage)")
    text = (passage or "").strip()
    if _CONTROL.search(text) or not (PASSAGE_MIN <= len(text) <= PASSAGE_MAX):
        raise PassageRefused("passage_length", f"the passage must be {PASSAGE_MIN} to {PASSAGE_MAX} characters of plain text")
    note = (source_note or "").strip()
    if len(note) > 300:
        raise PassageRefused("source_note_too_long", "the source note takes at most 300 characters")
    if not cch.title_in_excerpt(item.get("title") or "", text):
        raise PassageRefused("title_not_in_passage", "the passage does not contain the item's title as its registry records it")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"passage": {"sha256": sha, "chars": len(text), "source_note": note or None, "attached_at": at, "with_abstract": True},
            "limit": {"type": "passage_supplied", "label": PASSAGE_SUPPLIED_LABEL, "sha256": sha, "at": at}}


def needs_private_text(item: Dict[str, Any]) -> bool:
    """Whether a run must load this item's text from the private store: approved commentary, a company release's attached text, a
    chapter's transcribed passage, or a journal article's transcribed passage. The one list every route that starts a run reads from, so
    a class added later cannot be loaded by one route and forgotten by another (a chapter's passage was, at first, loaded by none)."""
    if item.get("class") == COMMENTARY:
        return bool(item.get("approved"))
    if item.get("release_text") or has_passage(item):
        return True
    return item.get("class") == SCHOLARLY_CHAPTER and (item.get("confirmation") or {}).get("registry") == cch.REGISTRY


async def confirm_with_passage(doi: Any, passage: str, source_note: str = "", http_get=None) -> Dict[str, Any]:
    """A peer-reviewed journal article whose Crossref record has NO abstract and that has no published abstract to supply, confirmed
    against Crossref as usual and evidenced by a passage the producer transcribed from the article itself.

    Many older articles - most of the history and philosophy of mathematics before the 1990s - were printed without an abstract, so the
    supplied-abstract route cannot take them, and the chapter route would mislabel them as books. The passage is treated as a chapter's
    passage is: it must contain the article's title as Crossref records it (so a passage from the wrong article is refused), it is pinned
    by its SHA-256, and the caller stores it privately - it is never in the list record, any list response or the feed. The item keeps its
    class, peer_reviewed, because a journal article is what it is; its limit says the passage was transcribed by the producer, because no
    code can tell whether the transcription is faithful. Refused when the identifier is not a DOI, when the registry already has an
    abstract (add it the ordinary way), or when the record is not a journal article. Raises pc.RegistryUnavailable.

    The returned item carries the passage under "private_text" for the caller to store; the caller removes it before saving the item."""
    parsed = parse_item(doi)
    if parsed.kind != "doi":
        return _refused(parsed, "passage_needs_a_doi", "only a DOI whose Crossref record has no abstract takes a transcribed passage")
    text = (passage or "").strip()
    if _CONTROL.search(text) or not (PASSAGE_MIN <= len(text) <= PASSAGE_MAX):
        return _refused(parsed, "passage_length", f"the passage must be {PASSAGE_MIN} to {PASSAGE_MAX} characters of plain text")
    note = (source_note or "").strip()
    if len(note) > 300:
        return _refused(parsed, "source_note_too_long", "the source note takes at most 300 characters")
    item = await confirm_registry_item(parsed, http_get=http_get, supplied_abstracts={parsed.ids_doi.lower(): text})
    if item["confirmation"]["status"] != CONFIRMED:
        return item
    if item["confirmation"].get("abstract_source") != "producer_supplied":
        return _refused(parsed, "registry_has_abstract", "the registry already has an abstract for this paper; add it by its DOI the ordinary way", cls=item["class"])
    if item["class"] != PEER_REVIEWED:
        return _refused(parsed, "passage_needs_a_journal_article", f"the record is classed {item['class']}", cls=item["class"])
    if not cch.title_in_excerpt(item.get("title") or "", text):
        return _refused(parsed, "title_not_in_passage", "the passage does not contain the article's title as its registry records it", cls=item["class"])
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # The passage stood in for the abstract only to pass the registry confirmation. It must not stay in the record: the list document is
    # returned by list routes, and the transcription is private.
    item["evidence_text"] = ""
    item["confirmation"].update({"abstract": "", "abstract_source": PASSAGE_SOURCE})
    item["passage"] = {"sha256": sha, "chars": len(text), "source_note": note or None, "attached_at": at}
    item["limits"] = [{"type": "passage_supplied", "label": PASSAGE_SUPPLIED_LABEL, "sha256": sha, "at": at}]
    item["private_text"] = text
    return item


def minimum_check(items: Sequence[Dict[str, Any]]) -> Tuple[bool, Dict[str, int]]:
    """At least MIN_NON_COMMENTARY confirmed, approved, non-commentary items (design §2.1, Q1). Commentary never counts, and neither does a
    withdrawn manuscript: it is content to talk about, not a source for any claim."""
    counts = {c: 0 for c in CLASSES}
    counts["withdrawn"] = 0
    for i in approved_items(items):
        if i.get("result_status") == "withdrawn":
            counts["withdrawn"] += 1
            continue
        counts[i["class"]] = counts.get(i["class"], 0) + 1
    non_commentary = sum(n for c, n in counts.items() if c not in (COMMENTARY, "withdrawn"))
    counts["non_commentary"] = non_commentary
    return non_commentary >= MIN_NON_COMMENTARY, counts


def _pin_of(item: Dict[str, Any]) -> Optional[str]:
    """The content pin of an item: the repository blob id of a manuscript, or the SHA-256 of the bytes of a company release fetched from a web address."""
    c = item.get("confirmation") or {}
    if c.get("registry") == cch.REGISTRY:
        return c.get("excerpt_sha256")
    return c.get("blob_sha") or (c.get("sha256") if c.get("registry") in ("web_release",) + STATEMENT_CLASSES else None)


STATEMENT_HASHED = ("date", "date_source", "authors", "checks_item_id", "what_checked", "checked_by", "undated")


def list_hash(pin: Dict[str, Any], items: Sequence[Dict[str, Any]], writer_notes: Optional[str] = None) -> str:
    """sha256 over the pin and the approved items (class, identity, title, evidence text), independent of order and of timestamps.
    Any edit to what is approved changes it; a re-confirmation that changes nothing material does not."""
    rows = sorted(({"id": i["item_id"], "class": i["class"], "key": item_key(i["identifiers"]), "title": i.get("title"),
                    "evidence_sha256": i.get("text_sha256") or hashlib.sha256((i.get("evidence_text") or "").encode()).hexdigest(),
                    # Text attached to a company release is part of what is approved: swapping it changes the hash. The key appears ONLY
                    # for an item that has attached text, so a list without any hashes exactly as it did before attaching existed; adding
                    # the key unconditionally invalidated every list approved earlier, which cannot be re-approved once frozen.
                    **({"release_text_sha256": (i["release_text"] or {}).get("sha256")} if i.get("release_text") else {}),
                    # The same for a journal article's transcribed passage: present only on an item that has one, so no earlier list's
                    # hash changes.
                    **({"passage_sha256": i["passage"]["sha256"]} if has_passage(i) else {}),
                    # A statement's status line is built from these fields, so changing any of them changes what is approved. Present only
                    # on the two statement classes, so no earlier list's hash changes.
                    **({"statement": {k: (i.get("confirmation") or {}).get(k) for k in STATEMENT_HASHED}} if i.get("class") in STATEMENT_CLASSES else {}),
                    "blob_sha": _pin_of(i), "status": i.get("result_status"),
                    "checked_by": i.get("checked_by")}
                   for i in approved_items(items)), key=lambda r: r["id"])
    payload = {"pin": {"repo": pin.get("repo"), "commit": pin.get("commit")}, "items": rows}
    if writer_notes:                          # present only on a list that has notes, so no earlier list's hash changes
        payload["writer_notes"] = writer_notes
    body = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(body.encode()).hexdigest()
