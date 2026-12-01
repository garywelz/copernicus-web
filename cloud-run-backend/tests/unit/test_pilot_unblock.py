"""Fixes after the four pilots failed closed (2026-11-30): copying thresholds, router false positives, peer-reviewed status, the References
stripper, undated statements, organisation names in the provenance paragraph, and a listed title contained in another listed title."""
import asyncio
import json

import pytest

import curated_attribution as ca
import curated_checks as cc
import curated_mode as cm
import curated_sources as cs
import named_work_check as nwc
import provenance as pv
import reference_sections as rs
import status_sentences as ss
from tests.unit.test_curated_mode import registry_item
from tests.unit.test_review_gates import make_run, preprint, record, script_of, statement


def journal(n, title, text, authors=("A Author",), venue="Nature"):
    i = registry_item(cs.PEER_REVIEWED, n)
    i.update({"title": title, "evidence_text": text, "authors": list(authors), "venue": venue})
    return i


ROBIN = journal(1, "A multi-agent system for automating scientific discovery",
                "Here we introduce Robin, a multi-agent system capable of fully automating both hypothesis generation and data analysis for "
                "experimental biology. Robin can generate hypotheses, propose experiments, interpret experimental results and generate updated "
                "hypotheses.", authors=("Ali E Ghareeb", "Benjamin Chang"))
HALICIN = journal(2, "A Deep Learning Approach to Antibiotic Discovery",
                  "Halicin is effective against Clostridioides difficile and pan-resistant Acinetobacter baumannii infections in murine models.",
                  authors=("Jonathan M Stokes",), venue="Cell")
OTHER = journal(3, "Another peer reviewed paper about enzymes", "We designed enzymes.")


# --- (a) twelve words against abstracts, eight against passages and commentary ---------------------------------------------------------
def test_an_abstract_needs_twelve_copied_words_and_a_passage_still_eight():
    p = preprint(text="We prove unconditionally that at least two thirds of the nontrivial zeros of the Riemann zeta function are simple and lie on "
                      "the critical line.")
    p[cm.PASSAGE_KEY] = "The argument was found over two interactive sessions and checked by repeated adversarial review by independent model instances."
    p["evidence_text"] = p["evidence_text"] + "\n\n" + p[cm.PASSAGE_KEY]
    rn = make_run([p, OTHER, HALICIN])
    nine_from_abstract = script_of("It shows that at least two thirds of the nontrivial zeros of the zeta function are simple.")      # ten words in a row
    assert not [v for v in rn.checks(nine_from_abstract) if v["kind"] == "verbatim_run"]
    twelve_from_abstract = script_of("They prove unconditionally that at least two thirds of the nontrivial zeros of the Riemann zeta function matter.")
    assert [v["words"] for v in rn.checks(twelve_from_abstract) if v["kind"] == "verbatim_run"] == [16]      # "prove unconditionally ... zeta function"
    eight_from_passage = script_of("It was checked by repeated adversarial review by independent model instances, they write.")
    assert [v["words"] for v in rn.checks(eight_from_passage) if v["kind"] == "verbatim_run"] == [9]


# --- (b) router false positives ----------------------------------------------------------------------------------------------------------
def test_a_name_in_a_listed_sources_abstract_credits_that_source():
    router = ca.Router(make_run([ROBIN, HALICIN, OTHER]))
    r = router.route("The developers of Robin claim it can generate hypotheses and propose experiments.")
    assert r.route != "unlisted_source"
    assert router.route("The developers of Zephyrine claim it can generate hypotheses.").route == "unlisted_source"


def test_a_genus_and_species_is_an_organism_not_a_person():
    assert ca.is_binomial("infections caused by Clostridioides difficile were treated", ["Clostridioides"])
    assert ca.is_binomial("against C. difficile in mice", ["C"])
    assert not ca.is_binomial("Robin claims it can generate hypotheses", ["Robin"])
    assert not ca.is_binomial("Lamzouri reports a new proof", ["Lamzouri"])


# --- (c) a peer-reviewed source said to be peer reviewed -----------------------------------------------------------------------------------
def test_saying_a_peer_reviewed_source_is_peer_reviewed_passes_as_status():
    router = ca.Router(make_run([ROBIN, HALICIN, preprint()]))
    r = router.route("The paper A Deep Learning Approach to Antibiotic Discovery is peer reviewed.")
    assert r.route == "status" and r.passed
    wrong = router.route("The paper More than two thirds of the zeta zeros are simple and on the critical line is peer reviewed.")
    assert not (wrong.route == "status" and wrong.passed)                 # a preprint is not peer reviewed
    assert router.route("A Deep Learning Approach to Antibiotic Discovery is peer reviewed and cures every infection.").route == "content"


def test_inside_a_content_sentence_the_judge_reads_the_record_for_a_peer_reviewed_paper_only():
    run_ = make_run([ROBIN, preprint(), OTHER])
    papers = {c.source_class: ca._with_record_line(c) for c in run_.confirmed_papers()}
    assert papers[cs.PEER_REVIEWED].abstract.startswith("Record: a peer-reviewed journal article in ")
    assert not papers[cs.PREPRINT].abstract.startswith("Record:")
    assert not run_.confirmed_papers()[0].abstract.startswith("Record:")      # the run's own record is untouched


def test_no_status_line_is_required_for_a_peer_reviewed_source():
    assert ss.clause_for(ROBIN, None) is None


# --- (d) the References stripper ---------------------------------------------------------------------------------------------------------
def test_rebuilding_references_on_a_description_that_has_them_leaves_one_section():
    old = ("Narrative.\n\n## References\n\n### Peer-reviewed papers\n\n- Old line one\n\n### Preprints (not peer reviewed)\n\n- Old line two\n\n"
           "## Hashtags\n#A #B")
    out = rs.strip_model_reference_sections(old)
    assert "Old line" not in out and "### Peer-reviewed" not in out and "## Hashtags" in out and out.startswith("Narrative.")
    flat = "Text.\n\n## References\n\n- a line\n\n## Hashtags\n#x"
    assert rs.strip_model_reference_sections(flat) == "Text.\n\n## Hashtags\n#x"


# --- (e) an undated page ---------------------------------------------------------------------------------------------------------------------
def test_an_undated_page_says_so_and_gives_the_day_it_was_read():
    s = statement(undated=True, date="2026-11-30", date_source="")
    assert s["confirmation"]["undated"] is True
    assert ss.follow_for(s) == "The page is undated; it was read on 30 November 2026."
    assert ss.sentence_for(s, cc.STATUS_UNVERIFIED).endswith(
        "is a public statement by its author or authors, not a paper, and it has not been peer reviewed. The page is undated; it was read on 30 November 2026.")
    dated = statement()
    assert cs.list_hash({"repo": "r", "commit": "c"}, [s]) != cs.list_hash({"repo": "r", "commit": "c"}, [dict(s, confirmation={**s["confirmation"], "undated": False})])
    assert record("x", undated=True)["confirmation"]["reason"] == "undated_record"
    assert ss.follow_for(dated).startswith("The date, 20 November 2026, is as given by")


# --- (f) organisations keep their names ----------------------------------------------------------------------------------------------------
def test_an_organisation_is_named_whole_and_a_person_by_surname():
    assert pv.short_name("Lean FRO") == "Lean FRO" and pv.short_name("Mathlib Initiative") == "Mathlib Initiative"
    assert pv.short_name("Clay Mathematics Institute") == "Clay Mathematics Institute"
    assert pv.short_name("Andrew Sutherland") == "Sutherland" and pv.short_name("OpenAI") == "OpenAI"
    r = record("x")
    para = pv.paragraph({"verified_by": {"value": "machine checks", "support": [{"item_id": r["item_id"], "quote": "x"}]}}, [r], {r["item_id"]: "P6"})
    assert "Lean FRO and Mathlib Initiative (P6, verification record)" in para


# --- (g) a listed title inside another listed title --------------------------------------------------------------------------------------
class P:
    def __init__(self, pid, title, authors, year):
        self.pid, self.title, self.authors, self.year = pid, title, authors, year


GNOME = P("P2", "Scaling deep learning for materials discovery", ["Amil Merchant"], 2023)
CRITIQUE = P("P4", "Artificial Intelligence Driving Materials Discovery? Perspective on the Article: Scaling Deep Learning for Materials Discovery",
             ["Anthony K Cheetham", "Ram Seshadri"], 2024)


@pytest.mark.parametrize("mention,expected", [
    ({"quote": "In materials science, a paper titled Scaling deep learning for materials discovery shows that models generalize.",
      "title_words": ["Scaling", "deep", "learning", "for", "materials", "discovery"], "authors": [], "year": None}, "P2"),
    ({"quote": "You mentioned the paper \"Scaling deep learning for materials discovery\" earlier.", "title_words": [], "authors": [], "year": None}, "P2"),
    ({"quote": "The perspective Artificial Intelligence Driving Materials Discovery? Perspective on the Article: Scaling Deep Learning for "
               "Materials Discovery questions it.", "title_words": [], "authors": [], "year": None}, "P4"),
])
def test_a_mention_of_the_shorter_title_names_it_and_a_mention_of_the_longer_names_that(mention, expected):
    assert nwc.match_mention(mention, [GNOME, CRITIQUE]) == expected


def test_a_card_may_record_a_status_with_its_quotation_and_it_is_shown_before_the_date():
    s = statement()
    card = pv.validate({"status": {"value": "the problem is still open", "support": [{"source": "P1", "quote": "The Riemann Hypothesis is the classic problem"}]},
                        "status_date": {"value": "2026-11-30"}}, [s], {s["item_id"]: s["evidence_text"]}, {s["item_id"]: "P1"})
    para = pv.paragraph(card, [s], {s["item_id"]: "P1"})
    assert para.index("Status: the problem is still open") < para.index("Status as of: 2026-11-30")
    assert pv.paragraph(pv.validate({}, [s], {s["item_id"]: s["evidence_text"]}, {s["item_id"]: "P1"}), [s], {}).count("no listed source states it") == 7      # every field, the new status field included
