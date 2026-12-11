"""Post-generation check: the script may name only confirmed papers (gap 3 fix 1, design 3.3).

One short model call finds every place where a specific work or its authors are named or alluded to (it returns
quotes, not judgments). Matching those mentions to the confirmed list is deterministic code: a listed author's
surname plus the year or title words. A mention that matches nothing is a violation; so is a "the link is in the
description" phrase that is not attached to a matched paper. The check fails closed: if it cannot run, the episode
is not accepted.

Nothing here knows about Firestore, audio or publishing. ``llm_call`` is injected so tests run offline.
"""
from __future__ import annotations

import asyncio
import json
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Optional, Sequence

from gemini_model import GEMINI_MODEL, log_model_version, output_limit, thinking_config

LlmCall = Callable[[str, str], Awaitable[str]]  # (system, user) -> JSON text

PROMPT_ID = "NAMED-WORKS@1"
SYSTEM = ("You find named scientific works in a podcast script. You return JSON only and never judge whether anything is true.")
INSTRUCTIONS = (
    "List every place in the TEXT where a specific published work, study or its authors are named or alluded to, for example "
    "'Smith and Jones showed ...', 'a 2025 paper by Lee', a quoted paper title, 'according to the Nature paper by ...'. "
    "Include the attribution even when no title is given.\n"
    "Do NOT include: well-known theories, laws or people with no specific work attached (for example Einstein's relativity), "
    "institutions, companies, journals named on their own, or the podcast hosts.\n"
    "For each mention return: quote (copied verbatim from the TEXT, at most 200 characters), authors (the surnames as written, with the first name or initials added when the text gives them, "
    "[] if none), year (an integer, or null), title_words (the distinctive words of any title quoted, [] if none).\n"
    "Return JSON: {\"mentions\": [{\"quote\": \"...\", \"authors\": [\"...\"], \"year\": 2025, \"title_words\": []}]}. "
    "Return {\"mentions\": []} if there are none. In quotes, write any mathematical notation as plain words or leave it out: "
    "never put a backslash or LaTeX command in the JSON."
)

LINK_PHRASE = re.compile(r"\b(?:links?|linked)\b[^.?!\n]{0,60}\b(?:description|show notes)\b|\bshow notes\b", re.I)


class NamingCheckUnavailable(Exception):
    """The check could not run (model error or unparseable answer). The episode must not be accepted unchecked."""

    def __init__(self, message: str, raw: str = ""):
        self.raw = (raw or "")[:300]  # start of the model's answer, for the administrator's diagnosis only
        super().__init__(message)


class NamingViolationError(Exception):
    """Raised when the script still names unlisted works after the allowed regenerations."""

    def __init__(self, violations: List[Dict[str, Any]]):
        self.violations = violations
        super().__init__(
            "The generated script names " + str(len(violations)) + " work(s) or phrase(s) that are not among the confirmed papers, "
            "and regeneration did not remove them, so no episode was published: " +
            "; ".join(violation_label(v) for v in violations[:6]) + ("; ..." if len(violations) > 6 else ""))


@dataclass
class NamingResult:
    violations: List[Dict[str, Any]] = field(default_factory=list)
    named_pids: List[str] = field(default_factory=list)  # confirmed papers the text names, in order of first mention
    mentions: List[Dict[str, Any]] = field(default_factory=list)  # every mention with its match

    @property
    def passed(self) -> bool:
        return not self.violations

    def summary(self) -> Dict[str, Any]:
        return {"passed": self.passed, "violations": self.violations, "named_pids": self.named_pids, "mentions": len(self.mentions)}


def violation_label(v: Dict[str, Any]) -> str:
    if v["kind"] == "unlisted_work":
        who = ", ".join(v.get("authors") or []) or "a work"
        return f"{who}{' (' + str(v['year']) + ')' if v.get('year') else ''}: \"{v['quote'][:80]}\""
    if v["kind"] == "unsourced_result":
        return f"a named result the sources do not name: \"{v['quote'][:80]}\""
    return f"a link-in-the-description phrase not attached to a listed paper: \"{v['quote'][:80]}\""


# ---------------------------------------------------------------- matching
def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def _surname(author: str) -> str:
    parts = _norm(author).split()
    return parts[-1] if parts else ""


def _words(s: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]{4,}", _norm(s))}


GROUP_MARKERS = ("collaboration", "consortium", "group", "team")


def _name_tokens(s: str) -> set:
    return {w for w in _norm(s).split() if w not in ("the", "and") and w not in GROUP_MARKERS}


def _surname_compatible(mention_author: str, listed_author: str) -> bool:
    """Same surname, and (when both give a first name or initial) the same first initial: 'Guanrui Wang' is not 'Yi Wang',
    but 'S. Wang' is 'Song Wang' and a bare 'Wang' matches either."""
    m, l = _norm(mention_author).split(), _norm(listed_author).split()
    if not m or not l or m[-1] != l[-1] or m[-1] in GROUP_MARKERS:
        return False
    if len(m) >= 2 and len(l) >= 2 and m[0][0] != l[0][0]:
        return False
    return True


_NOT_A_GIVEN_NAME = set("""and by the of from with in to as at for on according per that this their his her its our then so but also while when
first second third next now however similarly meanwhile recently today early later we it he she they what where which who how why if because since
after before during although yet still just even only both each every some any many most other another such like via without within among between
through these those there here again once further indeed""".split())


def _with_given_names(authors: Sequence[str], quote: str) -> List[str]:
    """The model is asked for surnames; when the quote shows a capitalised first name or initial right before a
    surname ('Song Wang', 'M.F. Perutz'), put it back so common surnames are not matched to the wrong person."""
    out = []
    for a in authors:
        if len(_norm(a).split()) == 1 and a.strip():
            m = re.search(r"((?:[A-Z][a-z\-']+|(?:[A-Z]\.\s?)+))\s+" + re.escape(a.strip()) + r"(?![A-Za-z])", quote or "")
            if m and _norm(m.group(1)).split() and _norm(m.group(1)).split()[0] not in _NOT_A_GIVEN_NAME:
                out.append(f"{m.group(1)} {a.strip()}")
                continue
        out.append(a)
    return out


def _tokens(s: str) -> List[str]:
    """Name tokens: accents, case and punctuation removed; a comma only separates tokens, so "Liu, Zhiqiang" and
    "Zhiqiang Liu" give the same tokens."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return [x for x in re.sub(r"[^a-z0-9]+", " ", s).split() if x]


def _token_match(a: str, b: str) -> bool:
    return a == b or (len(a) == 1 and b.startswith(a)) or (len(b) == 1 and a.startswith(b))


def _name_match(mention_author: str, listed_author: str) -> bool:
    """Order-free name match (handles "Surname, Given", "Given Surname" and compound surnames like "Valadez Huerta").
    Every token of the mention must match a token of the listed author (a one-letter token matches a token starting with
    it), and at least one mention word longer than one letter must equal a listed token exactly, so that an initial on the
    listed side ("R. D. L. Henderson") cannot stand in for a whole surname ("Robert L. Devaney")."""
    skip = set(GROUP_MARKERS) | {"the", "and"}
    m = [x for x in _tokens(mention_author) if x not in skip]
    l = [x for x in _tokens(listed_author) if x not in {"the", "and"}]
    if not m or not l:
        return False
    return all(any(_token_match(a, b) for b in l) for a in m) and any(len(a) > 1 and a in l for a in m)


def _group_sets(paper: Any) -> List[set]:
    """Token sets of a paper's group authors ("The LIGO Scientific Collaboration" -> {ligo, scientific}), whose
    surname-by-last-word would be the useless word "collaboration"."""
    return [_name_tokens(a) for a in paper.authors if any(m in _norm(a).split() for m in GROUP_MARKERS) and _name_tokens(a)]


# A phrase that ends in one of these is the name of a RESULT - a theorem, a conjecture, a formula - not the title of a paper. The checker
# can only ask "which listed paper is this?", and for "the free group factor alternative" the right answer is "none, and that is fine"
# (episodes 287 and 221, 2026-11-22). A named result still may not be invented: its own words must be in the sources.
RESULT_NOUNS = ("theorem", "theorems", "conjecture", "conjectures", "formula", "formulas", "formulae", "hypothesis", "hypotheses",
                "lemma", "lemmas", "lemmata", "alternative", "alternatives", "inequality", "inequalities", "problem", "problems",
                "principle", "principles")


_DASHES = re.compile(r"[‐‑‒–—―−-]")


def depossess(token: str) -> str:
    """"kaplanskys" -> "kaplansky". `_norm` removes the apostrophe, so a possessive arrives with its s attached."""
    return token[:-1] if len(token) > 4 and token.endswith("s") and not token.endswith("ss") else token


def unhyphenate(s: str) -> str:
    """Every dash form becomes a space, so a joined name is compared part by part: "Mézard–Parisi", "Mezard-Parisi" and "Mezard Parisi"
    all give the words {mezard, parisi}. `_norm` deletes dashes without a space in their place, which fuses the two surnames into one
    token that no source could ever match."""
    return _DASHES.sub(" ", s or "")


def _source_text(confirmed: Sequence[Any]) -> str:
    """Everything the list vouches for: titles, abstracts, and any release text attached to an item (which `curated_mode` supplies as the
    item's abstract)."""
    parts = []
    for c in confirmed:
        parts += [c.title or "", getattr(c, "abstract", "") or "", getattr(c, "evidence_text", "") or ""]
    return _norm(unhyphenate(" ".join(parts)))


def names_a_result(phrase: str) -> bool:
    """Whether `phrase` reads as the name of a result rather than the title of a work."""
    words = _norm(phrase).split()
    return bool(words) and words[-1] in RESULT_NOUNS


def reads_as_a_result(mention: Dict[str, Any], phrase: str, text: str) -> bool:
    """Whether this mention may be treated as the name of a result at all.

    A result noun is not enough on its own. A YEAR makes it a citation, and a title in QUOTATION MARKS is being given as the title of a
    work: "Smith's 2019 paper 'The Kadison-Singer Problem'" ends in a result noun but is a paper, and must stay an unlisted work however
    many of its words happen to appear in the sources. An author alone disqualifies nothing, because a result is often named after someone:
    "Kaplansky's direct-finiteness conjecture" is a conjecture, not a paper by Kaplansky."""
    if mention.get("year"):
        return False
    if not names_a_result(phrase):
        return False
    return not _is_quoted(text, phrase)


def result_name_in(mention: Dict[str, Any], quote: str) -> str:
    """The result name inside `quote`: the mention's own surnames, followed within a word or two by a result noun. Empty if there is none.

    A result named after people is extracted as its people, with no title: the model returned "the Mézard–Parisi formula" as a mention with
    authors ["Mézard", "Parisi"] and NO title words. Falling back to the whole quoted sentence made the reading depend on whether that
    sentence happened to end in a result noun - "...about the Mézard–Parisi formula?" did and two neighbouring sentences did not, so one
    came back as an unsourced result and two as unlisted works (episode 221, 2026-11-22). A sentence is not a name; only this span is.
    """
    names = {_norm(a).split()[-1] for a in (mention.get("authors") or []) if _norm(a)} - set(GROUP_MARKERS)
    if not names:
        return ""
    names |= {depossess(n) for n in names}
    toks = _norm(unhyphenate(quote)).split()
    for i, tok in enumerate(toks):
        # A result is usually named in the possessive, and `_norm` drops the apostrophe: "Kaplansky's" becomes "kaplanskys", which never
        # equalled the author "kaplansky", so three sentences naming Kaplansky's conjecture were refused (episode 197, 2026-11-22).
        if tok not in names and depossess(tok) not in names:
            continue
        start = i
        while start > 0 and (toks[start - 1] in names or depossess(toks[start - 1]) in names):   # "mezard parisi", both surnames
            start -= 1
        for j in range(i + 1, min(i + 4, len(toks))):       # within a word or two of the last surname
            if toks[j] in RESULT_NOUNS:
                return " ".join(toks[start:j + 1])
    return ""


def result_name(mention: Dict[str, Any], text: str) -> str:
    """The name of the result this mention refers to, or "" if it is not a named result at all. The one place that decision is made."""
    said = " ".join(mention.get("title_words") or []).strip()
    if said:
        return said if reads_as_a_result(mention, said, text) else ""
    if mention.get("year"):
        return ""
    inner = result_name_in(mention, mention.get("quote") or "")
    return inner if inner and not _is_quoted(text, inner) else ""


def result_is_sourced(phrase: str, confirmed: Sequence[Any]) -> bool:
    """A named result passes only if EVERY content word of its name is in the sources, the result noun included. "the free group factor
    alternative" passes when an attached manuscript names that alternative, and is refused when the sources only happen to speak of free
    group factors: dropping the head word was what let an unsourced name through, since "factor" is already inside "factors".

    A dash-joined name also passes when every part of it is present, so "Mezard-Parisi" is sourced by a text that writes "Mézard–Parisi".
    A bare result noun ("the theorem") names nothing and never passes."""
    haystack = _source_text(confirmed)
    said = _words(unhyphenate(phrase))
    if not said or not (said - set(RESULT_NOUNS)):
        return False
    return all(re.search(rf"(?<![a-z0-9]){re.escape(w)}(?:e?s)?(?![a-z0-9])", haystack) for w in said)


def _is_quoted(text: str, phrase: str) -> bool:
    """Whether the phrase appears inside quotation marks or backticks in the checked text: a quoted phrase is being given AS a title."""
    want = _norm(phrase)
    if not want:
        return False
    for m in _QUOTED_SPAN.finditer(text or ""):
        inner = next((g for g in m.groups() if g), "")
        if want and want in _norm(inner):
            return True
    return False


def is_own_subject(mention: Dict[str, Any], confirmed: Sequence[Any], text: str) -> bool:
    """A mention with no author, no year and no quoted title whose content words are all words of a listed title is the episode's own
    subject matter, not a separate work: "the Mézard–Parisi formula" inside an episode about the listed manuscript of that name."""
    if mention.get("authors") or mention.get("year"):
        return False
    phrase = " ".join(mention.get("title_words") or []) or (mention.get("quote") or "")
    if not phrase or _is_quoted(text, phrase):
        return False
    said = _words(unhyphenate(phrase))
    return bool(said) and any(said <= _words(unhyphenate(c.title)) for c in confirmed)


def title_forms(title: str) -> List[str]:
    """A listed title as it can appear in a script: as stored and, for a title holding LaTeX, as spoken."""
    from speakable import speakable
    title = title or ""
    spoken = speakable(title)
    return [title] if spoken == title else [title, spoken]


def _all_words(s: str) -> set:
    """Every word, short ones kept. `_words` drops anything under four letters, which is what makes two titles that differ only in "Two"
    and "Odd" compare equal."""
    return {w for w in re.findall(r"[a-z0-9]+", _norm(s))}


def _full_title_ranking(mention: Dict[str, Any], pool: Sequence) -> Optional[str]:
    """The pid of the one paper in `pool` whose FULL title (short words included) the mention fits best, or None.

    It fires ONLY when the tied candidates' titles are the same set of words to `_words`, which means the thing that tells them apart is a
    word under four letters ("...in Characteristic Two" against "...in Odd Characteristic"). A tie between candidates whose titles DO
    differ is a mention too vague to choose between them, and that must keep failing closed: "a 2011 paper by Alama" naming two of Alama's
    2011 papers matches neither.
    """
    tied = [c for c, _ in pool]
    if len(tied) < 2 or len({frozenset(_words(c.title)) for c in tied}) != 1:
        return None
    said = _all_words(" ".join(mention.get("title_words") or [])) | _all_words(mention.get("quote") or "")
    if not said:
        return None
    scored = sorted(((len(said & _all_words(c.title)), c.pid) for c in tied), reverse=True)
    if scored[0][0] >= 2 and scored[0][0] > scored[1][0]:
        return scored[0][1]
    return None


def _whole_title_contained(mention: Dict[str, Any], pool: Sequence) -> Optional[str]:
    """When one listed title is part of another ("Scaling deep learning for materials discovery" inside "Artificial Intelligence Driving
    Materials Discovery? Perspective on the Article: Scaling Deep Learning for Materials Discovery"), a mention matches both on shared
    words and the tie refused the listed paper as unlisted (pilot 3, 2026-11-30: 17 times). The mention names the candidate whose WHOLE title
    it contains; if several are contained, the one with the longest title, which a mention of the shorter one cannot contain."""
    said = _words(unhyphenate(" ".join(mention.get("title_words") or []) + " " + (mention.get("quote") or "")))
    contained = [(len(_words(unhyphenate(c.title))), c.pid) for c, _ in pool if _words(unhyphenate(c.title)) and _words(unhyphenate(c.title)) <= said]
    if not contained:
        return None
    contained.sort(reverse=True)
    if len(contained) == 1 or contained[0][0] > contained[1][0]:
        return contained[0][1]
    return None


def match_mention(mention: Dict[str, Any], confirmed: Sequence[Any], named_before: Sequence[str] = ()) -> Optional[str]:
    """pid of the confirmed paper this mention refers to, or None. Deterministic. `named_before` is the pids already matched
    earlier in the same text, used only to resolve a later "Alama's 2011 research" that gives no title."""
    names = {_norm(a).split()[-1] for a in (mention.get("authors") or []) if _norm(a)} - set(GROUP_MARKERS)  # empty means no usable author
    full_names = _with_given_names(mention.get("authors") or [], mention.get("quote") or "")
    mention_groups = [_name_tokens(a) for a in (mention.get("authors") or []) if _name_tokens(a)]
    quote_words = set(_norm(mention.get("quote") or "").split())
    tw = _words(" ".join(mention.get("title_words") or []))
    qw = _words(mention.get("quote") or "")  # title words can sit in the quoted passage itself ("work on `mizar-items`")
    year = mention.get("year")
    candidates = []  # (paper, title_overlap) for every paper the author and year (or title) fit
    for c in confirmed:
        gsets = _group_sets(c)
        title_overlap = len(tw & _words(c.title))
        year_ok = year is None or c.year is None or abs(int(year) - int(c.year)) <= 1 or title_overlap >= 2
        by_surname = any(_name_match(ma, la) for ma in full_names for la in c.authors)
        by_group = any(m and m <= g for m in mention_groups for g in gsets)
        by_group_in_quote = not names and any(g <= quote_words for g in gsets) and year is not None  # "the BESIII Collaboration's 2026 ..." with no author listed
        if by_surname or by_group or by_group_in_quote:
            if year_ok:
                candidates.append((c, len((tw | qw) & _words(c.title)) if tw or qw else 0))
        # A mention that names no author is matched on its title alone: three content words, or, for a title with fewer than three, the
        # mention's content words EXACTLY. "The irrationality exponent of pi is 2" keeps only {irrationality, exponent} once stopwords and
        # short words are dropped, so a sentence naming it exactly could never be matched and the listed manuscript was reported as
        # unlisted. Exactness matters: a different work whose title merely contains "irrationality exponent" must stay unlisted rather
        # than be read as this one.
        elif not names and (title_overlap >= 3 or (tw and tw == _words(c.title))):
            candidates.append((c, title_overlap))
        elif not names and not tw and len(qw & _words(c.title)) >= 3 and _words(unhyphenate(c.title)) <= _words(unhyphenate(mention.get("quote") or "")):
            candidates.append((c, len(qw & _words(c.title))))      # the title given whole in the quoted sentence, with no separate title words
    if not candidates and tw:
        # The mention gives a listed title EXACTLY, but an author who is not the listed one. The model credited the conjecture's namesake:
        # "For A Counterexample to Kaplansky's Direct-Finiteness Conjecture in Characteristic Two, OpenAI's catalogue lists a Lean
        # formalization" arrived with authors ["Kaplansky"], so the author branch found nothing and the title branch was never reached,
        # and a manuscript named in full was reported as unlisted (episode 197, 2026-11-22). The title decides and the author is recorded
        # as misattributed, which `persons_credited` reports in its own right. Exactness matters: a work that merely shares words with a
        # listed title stays unlisted.
        # Both sides must split dashes the same way: "Direct-Finiteness" is one token in `tw` and two in an unhyphenated title.
        # A LaTeX title is compared as stored and as spoken: "$`\Re s\gt 7/8`$" is said "real part of s greater than 7 over 8", and the model
        # can credit the hypothesis's namesake ("Riemann"), which sends the mention here; comparing the stored form alone refused the listed
        # manuscript in some reads and not others (zeta, 2026-12-01).
        said_u = _words(unhyphenate(" ".join(mention.get("title_words") or [])))
        exact = [c for c in confirmed if any(said_u == _words(unhyphenate(t)) for t in title_forms(c.title))]
        if not exact and said_u:
            # The extraction keeps at most 12 title words, so a long title ("...real part of s greater than" stops before "7 over 8") never
            # equals its listed title word for word. A listed title the quote carries WHOLE, and that holds every title word given, decides;
            # the longest such title when several are carried ("Riemann Hypothesis" sits inside the quasi-RH title); a tie decides nothing.
            # Both conditions matter: "Riemann's 1859 paper on the Riemann Hypothesis" carries Clay's title, but its title words are another work's.
            quote = _squash(mention.get("quote") or "")
            carried = sorted({(len(_squash(f)), c.pid) for c in confirmed for f in title_forms(c.title)
                              if len(_squash(f)) >= MIN_QUOTED_TITLE_LETTERS and _squash(f) in quote and said_u <= _words(unhyphenate(f))}, reverse=True)
            if carried and (len(carried) == 1 or carried[0][0] > carried[1][0]):
                exact = [c for c in confirmed if c.pid == carried[0][1]]
        pid = exact[0].pid if len(exact) == 1 else (_full_title_ranking(mention, [(c, 0) for c in exact]) if len(exact) > 1 else None)
        if pid:
            if names:
                mention["author_misattributed"] = True
            return pid
    if not candidates:
        return None
    if len(candidates) > 1 and not names:
        # Matched on titles alone, and more than one fits: the whole title the mention contains decides (before the shortcut below, which is
        # for a bare "Alama's work" that names an author and no title).
        contained = _whole_title_contained(mention, candidates)
        if contained:
            return contained
    if len(candidates) == 1 or not (year or tw):
        return candidates[0][0].pid  # one fit, or a bare "Alama's work" that names no specific paper
    # Several listed works fit the author and year: the title decides, otherwise nothing is matched (fail closed).
    exact = [x for x in candidates if year is not None and x[0].year is not None and int(x[0].year) == int(year)]
    pool = exact or candidates
    if len(pool) == 1:
        return pool[0][0].pid
    ranked = sorted(pool, key=lambda x: x[1], reverse=True)
    if ranked[0][1] >= 2 and ranked[0][1] > ranked[1][1]:
        return ranked[0][0].pid
    # Two listed works can be indistinguishable to `_words`, which keeps only words of four letters or more: "...Direct-Finiteness
    # Conjecture in Characteristic Two" and "...in Odd Characteristic" differ only in "Two" and "Odd", so both scored 5 and the tie refused
    # two titles that were on the list (episode 197, 2026-11-22). Before giving up, compare the whole title, short words included.
    whole = _full_title_ranking(mention, pool)
    if whole:
        return whole
    contained = _whole_title_contained(mention, pool)
    if contained:
        return contained
    # No title decides. A mention that gives no title at all ("Alama's 2011 research") refers back to a paper already named
    # in the text, but only when exactly one of the competing papers has been named before it.
    if not tw:
        earlier = [x[0].pid for x in pool if x[0].pid in set(named_before)]
        if len(earlier) == 1:
            return earlier[0]
    return None


def context_around(text: str, quote: str, span: int = 450) -> str:
    """A few sentences of the checked text around a quoted passage (about 450 characters each side, trimmed to word
    boundaries), so whoever reviews a flag can read it in place. '' if the quote cannot be found."""
    flat = re.sub(r"\s+", " ", text or "")
    q = re.sub(r"\s+", " ", quote or "").strip()[:60]
    i = flat.find(q) if q else -1
    if i < 0:
        return ""
    a, b = max(0, i - span), min(len(flat), i + len(quote) + span)
    if a > 0:
        a = flat.find(" ", a) + 1 or a
    if b < len(flat):
        b = flat.rfind(" ", 0, b) if flat.rfind(" ", 0, b) > i else b
    return flat[a:b].strip()


def _locate(text: str, quote: str) -> int:
    q = re.sub(r"\s+", " ", quote or "").strip()[:60]
    if not q:
        return -1
    flat = re.sub(r"\s+", " ", text)
    return flat.find(q)


def _parse(raw: str):
    """JSON from the model's answer: plain, then with code fences removed, then with stray backslashes (LaTeX in a
    quoted passage is not a valid JSON escape) doubled. Returns None if nothing parses."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", (raw or "").strip())
    for variant in (text, text.replace("\\", "\\\\").replace('\\\\"', '\\"')):
        try:
            return json.loads(variant)
        except Exception:
            pass
        i = variant.find("{")
        if i > 0:
            try:
                return json.JSONDecoder().raw_decode(variant[i:])[0]
            except Exception:
                pass
    return None


# ---------------------------------------------------------------- the check
async def _extract(llm_call: LlmCall, label: str, text: str) -> List[Dict[str, Any]]:
    user = f"{INSTRUCTIONS}\n\nTEXT ({label}):\n{text}"
    try:
        raw = await llm_call(SYSTEM, user)
    except Exception as e:
        raise NamingCheckUnavailable(f"named-work extraction failed: {type(e).__name__}: {e}")
    data = _parse(raw)
    ms = data.get("mentions") if isinstance(data, dict) else None
    if not isinstance(ms, list):
        raise NamingCheckUnavailable("named-work extraction returned an unparseable answer", raw)
    out = []
    for m in ms:
        if not isinstance(m, dict) or not (m.get("quote") or "").strip():
            continue
        yr = m.get("year")
        out.append({"quote": str(m["quote"])[:200], "authors": [str(a) for a in (m.get("authors") or [])][:6],
                    "year": int(yr) if isinstance(yr, (int, float)) or (isinstance(yr, str) and yr.isdigit()) else None,
                    "title_words": [str(w) for w in (m.get("title_words") or [])][:12], "where": label})
    return out


# The episode's own topic is not a work: a host who says 'today we're exploring "<the topic>"' has quoted the question, not a paper.
TOPIC_OVERLAP = 0.8
MIN_TOPIC_WORDS = 4


def is_topic_mention(mention: Dict[str, Any], topic: Optional[str]) -> bool:
    """True when a mention without authors quotes (nearly) the episode topic itself."""
    if not topic or mention.get("authors"):
        return False
    topic_words = _words(topic)
    for text in (mention.get("quote") or "", " ".join(mention.get("title_words") or [])):
        words = _words(text)
        if len(words) >= MIN_TOPIC_WORDS and len(words & topic_words) / len(words) >= TOPIC_OVERLAP:
            return True
    return False


# A listed work whose WHOLE title is quoted in the script is named, whether or not the model-based extraction above reported it. The extraction is told
# to leave out companies, so a sentence like: OpenAI's paper is titled "The Exponential Time Hypothesis is False" can come back with no mention at all (episode 2, 2026-11-04:
# the OpenAI manuscript was never counted as named, so its sentences went unchecked against its abstract and it was missing from the References).
# Narrow on purpose: only works that are not commentary (a commentary item's title is often just the subject's name, which a script says constantly), only a
# title of at least MIN_QUOTED_TITLE_LETTERS letters and digits, only inside quotation marks, and the whole title (ignoring case, accents, spaces and
# punctuation). It adds to the named works and never removes or excuses a violation.
MIN_QUOTED_TITLE_LETTERS = 12
_QUOTED_SPAN = re.compile(r'"([^"\n]{3,300})"|“([^”\n]{3,300})”|‘([^’\n]{3,300})’')


def _squash(s: str) -> str:
    return "".join(_norm(s).split())


def quoted_title_matches(script: str, confirmed: Sequence[Any]) -> List[Dict[str, Any]]:
    """(pid, quote) for every listed non-commentary work whose whole title is quoted in `script`, in the order the titles occur."""
    titles = {}
    for c in confirmed:
        if getattr(c, "source_class", None) == "commentary":
            continue
        for form in title_forms(getattr(c, "title", "") or ""):       # as stored and as spoken (a LaTeX title is quoted in its spoken form)
            t = _squash(form)
            if len(t) >= MIN_QUOTED_TITLE_LETTERS:
                titles.setdefault(t, c)
    out = []
    for m in _QUOTED_SPAN.finditer(script or ""):
        quoted = next(g for g in m.groups() if g)
        c = titles.get(_squash(quoted))
        if c is not None:
            out.append({"pid": c.pid, "quote": m.group(0)[:200], "title": c.title})
    return out


# A tool or system the host names without an author ("tools like 'mizar-items'") is not an unlisted paper when a listed paper's own title or
# abstract uses that name: the listed paper is where the name comes from. A name that no listed paper mentions is still a violation.
_QUOTED_NAME = re.compile(r"""`([^`]{3,60})`|"([^"]{3,60})"|(?<![A-Za-z0-9])'([^']{3,60})'(?![A-Za-z0-9])|\u2018([^\u2019]{3,60})\u2019|\u201c([^\u201d]{3,60})\u201d""")


def tool_names(mention: Dict[str, Any]) -> List[str]:
    names = []
    for m in _QUOTED_NAME.finditer(mention.get("quote") or ""):
        name = next(g for g in m.groups() if g)
        if len(name.split()) <= 4 and _norm(name):
            names.append(name)
    if not names:
        tw = [w for w in (mention.get("title_words") or []) if _norm(w)]
        if 1 <= len(tw) <= 2:
            names = tw
    return names


def match_tool_name(mention: Dict[str, Any], confirmed: Sequence[Any]) -> Optional[str]:
    """pid of the listed paper whose title or abstract contains every name the mention quotes, or None. Only for mentions without authors."""
    if mention.get("authors"):
        return None
    names = tool_names(mention)
    if not names:
        return None
    for c in confirmed:
        text = _norm(f"{c.title} {getattr(c, 'abstract', '') or ''}")
        if all(_norm(n) in text for n in names):
            return c.pid
    return None


async def check_naming(script: str, description: str, confirmed_papers: Sequence[Any], llm_call: LlmCall, topic: Optional[str] = None) -> NamingResult:
    """Check script and description. Raises NamingCheckUnavailable if the model step fails. `topic`: a quoted passage that is the episode's own
    topic is not a work."""
    body = (description or "")
    # the code-built reference sections are added later; strip any model-written ones so they are not read as mentions
    body = re.split(r"(?im)^#{1,3}\s*(?:references|further reading|bibliography|sources)\s*$", body)[0]
    mentions = await _extract(llm_call, "script", script)
    if body.strip():
        mentions += await _extract(llm_call, "description", body)

    result = NamingResult()
    seen_pids: List[str] = []
    unknown_position_matched = False
    matched_positions: List[int] = []
    for m in mentions:
        pid = match_mention(m, confirmed_papers, seen_pids)
        if pid is None and is_topic_mention(m, topic):
            m["pid"], m["ignored"] = None, "episode topic"
            result.mentions.append(m)
            continue
        if pid is None:
            pid = match_tool_name(m, confirmed_papers)
            if pid:
                m["matched_by"] = "tool name in the paper's title or abstract"
        m["pid"] = pid
        result.mentions.append(m)
        if pid:
            if pid not in seen_pids:
                seen_pids.append(pid)
            if m["where"] == "script":
                pos = _locate(script, m["quote"])
                if pos >= 0:
                    matched_positions.append(pos)
                else:
                    unknown_position_matched = True
        elif m["authors"] or m["title_words"]:
            where_text = script if m["where"] == "script" else body
            phrase = " ".join(m["title_words"] or []) or (m["quote"] or "")
            if is_own_subject(m, confirmed_papers, where_text):
                m["ignored"] = "the episode's own subject"
                continue
            named_result = result_name(m, where_text)
            if named_result:
                # Not a work, so "which listed paper is this?" is the wrong question. It must still be in the sources.
                if result_is_sourced(named_result, confirmed_papers):
                    m["ignored"] = "a named result, sourced"
                    continue
                result.violations.append({"kind": "unsourced_result", "where": m["where"], "quote": m["quote"],
                                          "authors": m["authors"], "year": m["year"], "title_words": m["title_words"],
                                          "context": context_around(where_text, m["quote"])})
                continue
            result.violations.append({"kind": "unlisted_work", "where": m["where"], "quote": m["quote"],
                                      "authors": m["authors"], "year": m["year"], "title_words": m["title_words"],
                                      "context": context_around(where_text, m["quote"])})
    for hit in quoted_title_matches(script, confirmed_papers):
        if hit["pid"] in seen_pids:
            continue
        seen_pids.append(hit["pid"])
        result.mentions.append({"quote": hit["quote"], "authors": [], "year": None, "title_words": hit["title"].split()[:12], "where": "script",
                                "pid": hit["pid"], "matched_by": "the whole title, quoted"})
        pos = _locate(script, hit["quote"])
        if pos >= 0:
            matched_positions.append(pos)
    result.named_pids = seen_pids

    flat = re.sub(r"\s+", " ", script)
    for ph in LINK_PHRASE.finditer(flat):
        near = any(ph.start() - 400 <= p <= ph.end() + 250 for p in matched_positions)
        if not near and not unknown_position_matched:
            result.violations.append({"kind": "link_phrase_unattached", "where": "script", "quote": ph.group(0)[:200],
                                      "context": flat[max(0, ph.start() - 450): ph.end() + 450].strip()})
    return result


def feedback_text(result: NamingResult, confirmed_papers: Sequence[Any]) -> str:
    """Instructions added to the next generation attempt, listing what was wrong and what is allowed."""
    allowed = "; ".join(f"[{c.pid}] {', '.join(c.authors[:2])}{' et al.' if len(c.authors) > 2 else ''} ({c.year})" for c in confirmed_papers)
    lines = [violation_label(v) for v in result.violations]
    several = []  # authors with more than one listed paper: the model must say which one
    for v in result.violations:
        for a in v.get("authors") or []:
            mine = [c for c in confirmed_papers if any(_name_match(a, la) for la in c.authors)]
            if len(mine) > 1 and a not in [x[0] for x in several]:
                several.append((a, mine))
    extra = "".join(
        f"\nThe list has {len(mine)} papers by {a}: " + "; ".join(f'[{c.pid}] "{c.title}" ({c.year})' for c in mine) +
        f". Whenever you mention {a}'s work, name the paper by its title (or its distinctive title words) so it is clear which one; "
        f"never write only '{a}'s {mine[0].year} research'.\n" for a, mine in several)
    return (
        "\n\n**YOUR PREVIOUS SCRIPT WAS REJECTED because it named works that are not in the numbered list, or promised a link "
        "for a paper that is not in the list:**\n- " + "\n- ".join(lines) +
        f"\n\nRewrite it so that it names ONLY these papers: {allowed}. Remove every other author, study or paper from the script "
        "and the description, and say \"the link is in the description\" only right after naming one of these papers.\n" + extra)


CHECK_MAX_OUTPUT_TOKENS = 8192
CHECK_THINKING_BUDGET = 0     # these calls extract structured text and need no reasoning; with dynamic thinking on, hidden reasoning counts
#                               against the output limit and a slow call returns an empty or cut-off answer (seen on the paper analyses on
#                               2026-10-12 and on the naming check on Cloud Run on 2026-10-14: four unreadable answers in a row, 30 s each)


def check_request(system: str, user: str, model: str = GEMINI_MODEL) -> Dict[str, Any]:
    """A check call's body. A 2.x model gets thinking off (CHECK_THINKING_BUDGET); a 3.x model cannot switch thinking off, so it gets the
    pinned low level (gemini_model.thinking_config), and the output limit leaves room for it."""
    return {"systemInstruction": {"parts": [{"text": system}]}, "contents": [{"parts": [{"text": user}]}],
            "generationConfig": {"temperature": 0, "maxOutputTokens": output_limit(model, CHECK_MAX_OUTPUT_TOKENS), "responseMimeType": "application/json",
                                 "thinkingConfig": thinking_config(model, CHECK_THINKING_BUDGET)}}


def check_reply_text(payload: Dict[str, Any]) -> str:
    """The text of a check call's reply; a call that did not finish with STOP raises (the caller treats it as a model error)."""
    cands = payload.get("candidates") or []
    if not cands:
        raise RuntimeError("no candidate in the reply" + (f" (blocked: {payload['promptFeedback']})" if payload.get("promptFeedback") else ""))
    finish = cands[0].get("finishReason")
    if finish not in (None, "STOP"):
        raise RuntimeError(f"the reply ended with {finish}, not STOP")
    parts = ((cands[0].get("content") or {}).get("parts")) or []
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def make_gemini_llm_call(api_key: str, model: str = GEMINI_MODEL, post=None) -> LlmCall:
    """Production wrapper: the same Google AI key the generator already uses, temperature 0, JSON out, thinking off (REST, because the older
    SDK cannot set the thinking budget). Used by the naming check, the attribution check and the focused-query writer."""
    import requests
    send = post or requests.post

    async def call(system: str, user: str) -> str:
        def run() -> str:
            r = send(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                     headers={"x-goog-api-key": api_key, "Content-Type": "application/json"}, json=check_request(system, user, model), timeout=120)
            if r.status_code != 200:
                raise RuntimeError(f"{model} answered HTTP {r.status_code}: {r.text[:200]}")
            payload = r.json()
            log_model_version(model, payload, "check")
            return check_reply_text(payload)
        return await asyncio.to_thread(run)
    return call
