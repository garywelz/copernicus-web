"""A listed title holding LaTeX is named in a script in its spoken form, and the naming check must accept that form wherever it compares a
whole title (zeta, 2026-12-01). The model sometimes credited the hypothesis's namesake ("Riemann") as the author; that sent the mention to the
exact-title fallback, which compared the stored LaTeX title only, so the listed manuscript was reported as an unlisted work in some reads and not
in others. Offline: the mentions are given directly or the model call is faked."""
import asyncio
import json

import named_work_check as nw
import paper_confirmation as pc
from speakable import speakable


def paper(pid, title, authors, year, cls=None):
    p = pc.ConfirmedPaper(pid=pid, title=title, authors=authors, year=year, venue=None,
                          ids={"arxiv": None, "arxiv_version": None, "pmid": None, "doi": None}, url="https://example.org/" + pid, abstract="Abstract.",
                          registry="openai_math", confirmed_at="t", title_match=1.0)
    p.source_class = cls
    return p


QUASI = paper("P3", "The Quasi-Riemann Hypothesis: A Zero-Free Half-Plane $`\Re s\gt 7/8`$", ["OpenAI"], 2026, "company_release")
REMARK = paper("P4", "Remark on a Lean proof of the Riemann Hypothesis", ["Levent Alpöge"], 2026, "public_statement")
CLAY = paper("P6", "Riemann Hypothesis", ["Clay Mathematics Institute"], 2026, "public_statement")
CONFIRMED = [QUASI, REMARK, CLAY]
SPOKEN = speakable(QUASI.title)


def mention(authors, title_words, year=2026):
    return {"quote": SPOKEN, "authors": authors, "year": year, "title_words": title_words, "where": "script"}


def test_spoken_form_differs_from_stored():
    assert SPOKEN != QUASI.title and "greater than" in SPOKEN
    assert nw.title_forms(QUASI.title) == [QUASI.title, SPOKEN]
    assert nw.title_forms(REMARK.title) == [REMARK.title]


def test_namesake_author_with_spoken_title_matches_the_listed_work():
    m = mention(["Riemann"], SPOKEN.split())
    assert nw.match_mention(m, CONFIRMED) == "P3"
    assert m.get("author_misattributed") is True


def test_every_author_the_model_gives_reaches_the_same_work():
    for authors in ([], ["OpenAI"], ["Riemann"], ["Bernhard Riemann"]):
        assert nw.match_mention(mention(authors, SPOKEN.split()), CONFIRMED) == "P3", authors


def test_a_different_title_with_the_namesake_stays_unlisted():
    m = mention(["Riemann"], "On the Number of Primes Less Than a Given Magnitude".split(), year=1859)
    assert nw.match_mention(m, CONFIRMED) is None


def test_title_words_cut_at_twelve_still_match_by_the_quoted_title():
    # what the model gave in the zeta reads: twelve title words, ending before "7 over 8"
    m = mention(["Riemann"], SPOKEN.split()[:12])
    assert nw.match_mention(m, CONFIRMED) == "P3"


def test_a_quote_carrying_a_listed_title_inside_another_works_name_stays_unlisted():
    # the quote carries Clay's "Riemann Hypothesis", but the title words are Riemann's 1859 paper, which is not on the list
    m = {"quote": "Riemann's 1859 paper on the Riemann Hypothesis, On the Number of Primes Less Than a Given Magnitude", "authors": ["Riemann"],
         "year": 1859, "title_words": "On the Number of Primes Less Than a Given Magnitude".split(), "where": "script"}
    assert nw.match_mention(m, CONFIRMED) is None


def test_the_longest_carried_title_wins():
    m = mention(["Riemann"], ["Quasi-Riemann", "Hypothesis"])
    assert nw.match_mention(m, CONFIRMED) == "P3"


def test_quoted_spoken_title_counts_as_named():
    script = f'EXPERT: OpenAI\'s manuscript, "{SPOKEN}," makes a weaker claim.'
    hits = nw.quoted_title_matches(script, CONFIRMED)
    assert [h["pid"] for h in hits] == ["P3"]


def test_check_naming_passes_when_the_model_credits_the_namesake():
    script = f'EXPERT: "{SPOKEN}" has not been peer reviewed.'
    reply = json.dumps({"mentions": [{"quote": SPOKEN, "authors": ["Riemann"], "year": 2026, "title_words": SPOKEN.split()}]})

    async def llm(system, user):
        return reply
    res = asyncio.new_event_loop().run_until_complete(nw.check_naming(script, "", CONFIRMED, llm))
    assert not [v for v in res.violations if v["kind"] == "unlisted_work"], res.violations
    assert "P3" in res.named_pids
