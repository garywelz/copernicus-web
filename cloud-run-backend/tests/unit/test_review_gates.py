"""The December review gates (Gary's design of 2026-11-29): the public-statement and verification-record classes (BULLETIN 057) with their fixed
status lines, dated lines for live claims, the title-status check, the numbers-in-sources check, the attributed-quote exception for banned
phrases, the copying check over abstracts and attached text, the hostile referee, the provenance card and the review packet. Offline throughout:
every fetch and every model call is faked."""
import asyncio
import json

import pytest

import curated_checks as cc
import curated_mode as cm
import curated_sources as cs
import curated_statement as cst
import hostile_referee as hr
import provenance as pv
import review_gates as rg
import review_packet as rp
import script_style
import status_sentences as ss
from safe_fetch import FetchResult
from tests.unit.test_curated_mode import PIN, registry_item, release_item


def run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


# --- fixtures ---------------------------------------------------------------------------------------------------------------------------
REMARK_URL = "https://alpo.ge/remark.pdf"
REMARK_TEXT = ("The Riemann Hypothesis is the classic problem in number theory. I believe I have, working with Claude, discovered a proof of the "
               "Riemann Hypothesis. In fact, the method easily extends much further, resolving the so-called Generalized Riemann Hypothesis. "
               "Claude and I have also formalized the arguments without assumptions. I decided to only present Lean.")
FRO_URL = "https://leanprover-community.github.io/blog/posts/riemann-hypothesis/"
FRO_HTML = ("<html><body><h1>Lean verification of the Riemann Hypothesis</h1><p>Joint statement by the Lean FRO and the Mathlib Initiative. "
            "We hereby certify that both the statement and the proof of the Riemann Hypothesis are correct. The proof was checked by Lean's "
            "official kernel and several independent checkers.</p></body></html>").encode()


class Web:
    def __init__(self, answers):
        self.answers = answers

    async def __call__(self, url, **kw):
        return self.answers[url]


def pdf(text):
    return FetchResult(200, {"content-type": "application/pdf"}, b"%PDF-1.7\n" + text.encode() + b"\n%%EOF", REMARK_URL)


def reader(body):
    return body.decode("latin-1").split("\n", 1)[1].rsplit("\n", 1)[0]


def statement(**kw):
    args = dict(url=REMARK_URL, title="Remark on a Lean proof of the Riemann Hypothesis", authors=["Levent Alpöge"], date="2026-11-20",
                date_source="the Lean FRO and Mathlib Initiative statement", anchor="I believe I have, working with Claude, discovered a proof")
    args.update(kw)
    return run(cst.confirm_statement(cs.PUBLIC_STATEMENT, fetch=Web({REMARK_URL: pdf(REMARK_TEXT)}), pdf_reader=reader, **args))


def record(checks_item_id, **kw):
    args = dict(url=FRO_URL, title="Lean verification of the Riemann Hypothesis", authors=["Lean FRO", "Mathlib Initiative"], date="2026-11-21",
                date_source="the statement itself", anchor="We hereby certify that both the statement and the proof of the Riemann Hypothesis",
                what_checked="the statement and the proof of the Riemann Hypothesis in Lean", checked_by="the Lean FRO and the Mathlib Initiative",
                checks_item_id=checks_item_id)
    args.update(kw)
    return run(cst.confirm_statement(cs.VERIFICATION_RECORD, fetch=Web({FRO_URL: FetchResult(200, {"content-type": "text/html"}, FRO_HTML, FRO_URL)}),
                                     **args))


def make_run(items, title=None):
    pids = {i["item_id"]: f"P{n}" for n, i in enumerate(items, start=1)}
    return cm.CuratedRun(list_id="L", list_hash="h", pin=dict(PIN), topic="zeta zeros", items=[dict(i) for i in items], pids=pids, title=title)


def preprint(title="More than two thirds of the zeta zeros are simple and on the critical line", text=None, n=7):
    i = registry_item(cs.PREPRINT, n, registry="arxiv")
    i["title"] = title
    i["evidence_text"] = text or ("We prove unconditionally that at least two thirds of the nontrivial zeros of the Riemann zeta function are simple "
                                  "and lie on the critical line, and that at least five sixths are distinct; the previous records are 5/12 and "
                                  "0.6603. The results are formally verified in Lean 4.")
    i["authors"] = ["Levent Alpöge", "Ralph Furman"]
    return i


def script_of(*sentences):
    return "\n".join(f"EXPERT: {s}" for s in sentences)


# --- the two classes ----------------------------------------------------------------------------------------------------------------
def test_a_public_statement_without_a_title_of_its_own_is_confirmed_by_its_anchor_and_the_author_in_its_address():
    s = statement()
    assert s["class"] == cs.PUBLIC_STATEMENT and s["confirmation"]["status"] == cs.CONFIRMED
    c = s["confirmation"]
    assert c["title_in_document"] is False                       # remark.pdf has no title; the record says the title is the producer's
    assert c["date"] == "2026-11-20" and c["date_source"] == "the Lean FRO and Mathlib Initiative statement"
    assert len(c["sha256"]) == 64 and s["identifiers"] == {"statement_url": REMARK_URL}


@pytest.mark.parametrize("kw,reason", [
    (dict(anchor="a phrase of more than forty characters that is not there"), "anchor_not_in_document"),
    (dict(authors=["Somebody Else"]), "author_not_found"),
    (dict(date_source="Lean FRO v4.33.1"), "bad_date_source"),
    (dict(anchor="too short"), "bad_anchor"),
    (dict(url="http://alpo.ge/remark.pdf"), "not_https"),
])
def test_a_statement_that_does_not_check_out_is_refused(kw, reason):
    assert statement(**kw)["confirmation"]["reason"] == reason


def test_a_verification_record_names_what_was_checked_by_whom_and_the_item_it_checked():
    r = record("abc")
    assert r["class"] == cs.VERIFICATION_RECORD and r["confirmation"]["checks_item_id"] == "abc"
    assert record("abc", what_checked="version 4.33.1")["confirmation"]["reason"] == "bad_status_text"
    assert record("")["confirmation"]["reason"] == "bad_checks_item"


def test_the_fixed_status_lines_are_garys_words():
    s, r = statement(), record("x")
    assert ss.sentence_for(s, cc.STATUS_UNVERIFIED) == (
        "“Remark on a Lean proof of the Riemann Hypothesis” is a public statement by its author or authors, not a paper, and it has not been "
        "peer reviewed. The date, 20 November 2026, is as given by the Lean FRO and Mathlib Initiative statement.")
    assert ss.sentence_for(r, None) == (
        "“Lean verification of the Riemann Hypothesis” is a verification record, dated 21 November 2026: it reports a check of the statement "
        "and the proof of the Riemann Hypothesis in Lean by the Lean FRO and the Mathlib Initiative. It is not a review of a written proof, and "
        "it is not peer review.")


def test_a_record_never_upgrades_the_claim_it_checked():
    s = statement()
    r = record(s["item_id"])
    rn = make_run([s, r, preprint()])
    assert rn.status_of(s) == cc.STATUS_UNVERIFIED and rn.status_of(r) is None
    bad = script_of("The remark on a Lean proof of the Riemann Hypothesis is now certified.")
    assert any(v["kind"] == "forbidden_term" and v["term"] == "certified" for v in cc.check_status_wording(bad, rn.results()))
    ok = script_of("The Lean FRO and the Mathlib Initiative certify that the statement and the proof are correct.")
    assert not [v for v in cc.check_status_wording(ok, rn.results()) if v["term"] == "certified"]


def test_the_statement_fields_are_part_of_what_is_approved_and_old_lists_hash_as_before():
    s = statement()
    other = dict(s, confirmation=dict(s["confirmation"], date_source="the statement itself"))
    assert cs.list_hash(PIN, [s]) != cs.list_hash(PIN, [other])
    plain = [registry_item(cs.PEER_REVIEWED, 1)]
    assert cs.list_hash(PIN, plain) == cs.list_hash(PIN, [dict(plain[0])])


def test_statements_count_toward_the_minimum_and_are_listed_under_their_own_heading():
    s, r = statement(), record("x")
    ok, counts = cs.minimum_check([s, r, preprint()])
    assert ok and counts[cs.PUBLIC_STATEMENT] == 1 and counts[cs.VERIFICATION_RECORD] == 1
    c = cm.confirmed_from_item(s, "P1")
    line = cm.source_line(c, cs.PUBLIC_STATEMENT)
    assert "Alpöge (20 November 2026)" in line and "sha256 " in line and "not peer reviewed" in line


# --- status sentences -------------------------------------------------------------------------------------------------------------------
def test_the_statement_line_may_open_with_this_is_after_a_sentence_that_names_it_and_must_be_followed_by_its_date_line():
    s = statement()
    rn = make_run([s, preprint(), registry_item(cs.PEER_REVIEWED, 3)])
    named = "Alpöge's remark on a Lean proof of the Riemann Hypothesis appeared on his website."
    good = script_of(named, f"This is {ss.PUBLIC_STATEMENT_CLAUSE}.", ss.follow_for(s),
                     "“More than two thirds of the zeta zeros are simple and on the critical line” is a preprint, so it has not been peer reviewed.")
    assert not [v for v in ss.check(good, rn) if v["pid"] == "P1"]
    missing = script_of(named, f"This is {ss.PUBLIC_STATEMENT_CLAUSE}.", "It appeared on a Thursday.")
    assert [v["kind"] for v in ss.check(missing, rn) if v["pid"] == "P1"] == ["status_follow_missing"]


def test_a_live_company_release_carries_the_date_its_status_was_established():
    rel = release_item()
    assert ss.clause_for(rel, cc.STATUS_UNVERIFIED) == "has not been peer reviewed or independently checked, as of 30 October 2026"
    assert ss.collective_clause_for(ss.clause_for(rel, cc.STATUS_UNVERIFIED)) == \
        "have not been peer reviewed or independently checked, as of 30 October 2026"
    withdrawn = release_item(status=cc.STATUS_WITHDRAWN)
    assert "as of" not in ss.clause_for(withdrawn, cc.STATUS_WITHDRAWN)
    undated = dict(rel, confirmation={k: v for k, v in rel["confirmation"].items() if k != "confirmed_at"})
    assert ss.clause_for(undated, cc.STATUS_UNVERIFIED) == "has not been peer reviewed or independently checked"


# --- numbers ------------------------------------------------------------------------------------------------------------------------------
def test_numbers_are_compared_by_value_with_the_sources():
    rn = make_run([preprint(), registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    ok = script_of("The preprint says at least two-thirds of the zeros are simple, and five-sixths are distinct.",
                   "The previous records were five twelfths and zero point six six zero three.", "It is formalized in Lean 4.")
    assert rg.check_numbers(ok, rn) == []
    bad = script_of("The preprint says at least seventy percent of the zeros are simple.")
    assert [v["number"] for v in rg.check_numbers(bad, rn)] == ["seventy percent"]


def test_a_number_rounded_to_the_places_spoken_passes_and_one_cut_short_or_put_another_way_does_not():
    rn = make_run([preprint(text="The bound is at most 7.103205334137, then at most 7.101862832357; a success rate of 13/69 = 19% and 67.25% simple."),
                   registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    assert rg.check_numbers(script_of("The bound is approximately seven point one zero three."), rn) == []
    assert rg.check_numbers(script_of("The bound is about seven point one."), rn) == []
    assert rg.check_numbers(script_of("The bound is seven point one."), rn) == []                              # places spoken: rounding needs no hedge
    assert rg.check_numbers(script_of("At least sixty-seven point three percent are simple."), rn) == []     # 67.25 rounds half up to 67.3
    cut = rg.check_numbers(script_of("It fell to approximately seven point one zero one eight."), rn)        # 7.1018... rounds to 7.1019
    assert [v["number"] for v in cut] == ["seven point one zero one eight"]
    other_way = rg.check_numbers(script_of("Nearly one in five designs worked."), rn)                          # 19% put as 1/5 = 20%
    assert [v["number"] for v in other_way] == ["five"]
    assert rg.check_numbers(script_of("About nineteen percent of the designs worked."), rn) == []


def test_exact_decimals_and_counting_words():
    rn = make_run([preprint(text="The constants become 0.6725 and 0.8362."), registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    assert rg.check_numbers(script_of("The constant becomes zero point six seven two five."), rn) == []
    assert rg.check_numbers(script_of("The constant becomes zero point six eight."), rn)                       # 0.6725 rounds to 0.67, not 0.68
    assert rg.check_numbers(script_of("The constant becomes zero point six seven."), rn) == []
    assert rg.check_numbers(script_of("Two papers and three sources say one thing."), rn) == []


def test_the_dates_in_the_code_written_status_lines_are_not_charged():
    rel = release_item()
    rn = make_run([rel, registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    line = f"“{rel['title']}” {ss.clause_for(rel, cc.STATUS_UNVERIFIED)}."
    assert rg.check_numbers(script_of(line), rn) == []


def test_a_run_reports_a_number_no_source_states_through_its_checks():
    rn = make_run([preprint(), registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    assert any(v["kind"] == "number_not_in_sources" for v in rn.checks(script_of("Nine hundred mathematicians agree.")))


# --- copying from abstracts and attached text --------------------------------------------------------------------------------------------
def test_eight_words_copied_from_an_abstract_are_now_refused():
    rn = make_run([preprint(), registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    copied = script_of("It shows that at least two thirds of the nontrivial zeros of the Riemann zeta function are simple.")
    assert any(v["kind"] == "verbatim_run" for v in rn.checks(copied))
    title_only = script_of("Consider “More than two thirds of the zeta zeros are simple and on the critical line”, a preprint.")
    assert not any(v["kind"] == "verbatim_run" for v in rn.checks(title_only))


def test_text_attached_to_a_company_release_is_covered_too():
    rel = release_item(evidence_text="We give an algorithm that counts satisfying assignments in subexponential time on every input we tried.")
    rn = make_run([rel, registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    # twelve or more words from attached text (since 2026-11-30; eight before)
    assert any(v["kind"] == "verbatim_run" for v in rn.checks(script_of("OpenAI says an algorithm that counts satisfying assignments in subexponential time on every input we tried works.")))


# --- title status -----------------------------------------------------------------------------------------------------------------------
def test_a_title_states_an_unrefereed_claim_only_as_a_question_or_an_attributed_claim():
    rn = make_run([statement(), preprint(), registry_item(cs.PEER_REVIEWED, 3)])
    assert [v["kind"] for v in rg.check_title_status("The Riemann Hypothesis is proved", rn)] == ["title_own_voice_status", "title_not_status_framed"]
    assert rg.check_title_status("Is the Riemann Hypothesis proved?", rn) == []
    assert rg.check_title_status("Alpöge says a Lean proof settles the Riemann Hypothesis", rn) == []
    assert [v["kind"] for v in rg.check_title_status("A Lean proof of the Riemann Hypothesis", rn)] == ["title_not_status_framed"]


def test_a_peer_reviewed_list_may_have_a_plain_title_but_never_an_own_voice_verdict():
    rn = make_run([registry_item(cs.PEER_REVIEWED, n) for n in (1, 2, 3)])
    assert rg.check_title_status("Antibiotics found by deep learning", rn) == []
    assert [v["kind"] for v in rg.check_title_status("Deep learning solved antibiotic discovery", rn)] == ["title_own_voice_status"]


def test_preprints_alone_frame_the_title():
    rn = make_run([preprint(n=n, title=f"Preprint {n} on zeta zeros and the critical line") for n in (1, 2, 3)])
    assert rg.check_title_status("Two thirds of the zeta zeros lie on the line", rn)
    assert rg.check_title_status("Do two thirds of the zeta zeros lie on the line?", rn) == []


# --- banned phrases inside attributed quotations ------------------------------------------------------------------------------------------
def test_a_banned_word_quoted_from_a_source_and_attributed_is_the_sources_word():
    src = ["The authors call the result groundbreaking for the field."]
    quoted = "HOST: As the authors put it, the result is “groundbreaking for the field”."
    assert script_style.banned_phrase_hits(quoted, "", quote_sources=src) == []
    assert script_style.banned_phrase_hits(quoted, "")                                         # without sources: still a hit
    unattributed = "HOST: The result is “groundbreaking for the field”."
    assert script_style.banned_phrase_hits(unattributed, "", quote_sources=src)
    not_in_source = "HOST: As the authors put it, the result is “groundbreaking in every way”."
    assert script_style.banned_phrase_hits(not_in_source, "", quote_sources=src)
    own_voice = "HOST: As the authors put it, this groundbreaking result “matters for the field”."
    assert script_style.banned_phrase_hits(own_voice, "", quote_sources=src)


# --- tier --------------------------------------------------------------------------------------------------------------------------
def test_tier_two_for_statements_and_for_anthropic_or_claude_results():
    assert rg.tier_of([registry_item(cs.PEER_REVIEWED, n) for n in (1, 2, 3)])["tier"] == 1
    assert rg.tier_of([preprint(), registry_item(cs.PEER_REVIEWED, 2)])["tier"] == 1
    claude = preprint(text="The argument was found and written by Claude, an AI model.")
    assert rg.tier_of([claude])["tier"] == 2
    assert rg.tier_of([statement()])["tier"] == 2


# --- the hostile referee --------------------------------------------------------------------------------------------------------------
def fake(reply):
    async def call(system, user):
        assert "hostile referee" in system and "SCRIPT:" in user
        return json.dumps(reply)
    return call


SCRIPT = script_of("The preprint proves the Riemann Hypothesis for every L-function.", "It was refereed by Annals.",
                   "The authors write that Claude found the argument.")


def test_only_roster_b_non_anthropic_judges_are_used():
    assert [m for _, m in hr.REFEREE_MEMBERS] == ["gpt-5.4-mini-2026-03-17", "gemini-3.8-flash"]
    assert not any("claude" in m for _, m in hr.REFEREE_MEMBERS)
    calls = hr.production_calls(openai_key="", google_key="")
    assert sorted(calls) == ["gemini-3.8-flash", "gpt-5.4-mini-2026-03-17"]


def test_an_objection_both_judges_raise_holds_the_episode_and_one_judges_objection_goes_to_the_packet():
    rn = make_run([preprint(), registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    a = {"objections": [{"sentence": "The preprint proves the Riemann Hypothesis for every L-function.", "kind": "claim_beyond_sources", "reason": "x", "source": "P1"},
                        {"sentence": "It was refereed by Annals.", "kind": "status_overstated", "reason": "y", "source": "P1"},
                        {"sentence": "A sentence that is not in the script at all, invented.", "kind": "other", "reason": "z", "source": "P1"}]}
    b = {"objections": [{"sentence": "The preprint proves the Riemann Hypothesis for every L-function", "kind": "status_overstated", "reason": "w", "source": "P1"}]}
    res = run(hr.referee(rn, SCRIPT, calls={"m1": fake(a), "m2": fake(b)}, sleep=lambda s: asyncio.sleep(0)))
    assert res.dropped == {"m1": 1, "m2": 0}
    assert [o["agreed"] for o in res.objections] == [True, False] and res.hold
    one = run(hr.referee(rn, SCRIPT, calls={"m1": fake(a), "m2": fake({"objections": []})}, sleep=lambda s: asyncio.sleep(0)))
    assert not one.hold and len(one.objections) == 2


def test_a_judge_that_cannot_answer_holds_the_episode():
    async def broken(system, user):
        raise RuntimeError("HTTP 500")
    rn = make_run([preprint(), registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    res = run(hr.referee(rn, SCRIPT, calls={"m1": fake({"objections": []}), "m2": broken}, retries=1, sleep=lambda s: asyncio.sleep(0)))
    assert res.hold and "m2" in res.errors
    assert "no answer from m2" in str(hr.RefereeHold(res))


# --- the provenance card ---------------------------------------------------------------------------------------------------------------
def card_run():
    s = statement()
    p = preprint(text="The argument was found and written by Claude, an AI model, over two interactive sessions. The problem was posed by "
                      "Jarred Sumner. We verified the proof and are responsible for its content.")
    items = [s, p, registry_item(cs.PEER_REVIEWED, 3)]
    return items, {i["item_id"]: i["evidence_text"] for i in items}, {i["item_id"]: f"P{n}" for n, i in enumerate(items, start=1)}


def test_every_card_field_is_supported_by_a_quotation_from_a_listed_source_or_not_stated():
    items, texts, pids = card_run()
    card = pv.validate({"posed_by": {"value": "Jarred Sumner", "support": [{"source": "P2", "quote": "The problem was posed by Jarred Sumner"}]},
                        "found_by": {"value": "Claude", "support": [{"source": "P2", "quote": "found and written by Claude, an AI model"}]},
                        "refereed": "not stated", "status_date": {"value": "2026-11-29"}}, items, texts, pids)
    assert card["verified_by"] == {"value": "not stated"} and card["posed_by"]["support"][0]["item_id"] == items[1]["item_id"]
    para = pv.paragraph(card, items, pids)
    assert "Posed by: Jarred Sumner — Furman" in para or "Posed by: Jarred Sumner — Alpöge and Furman" in para
    assert "Verified by: no listed source states it." in para


@pytest.mark.parametrize("card,why", [
    ({"posed_by": {"value": "Gary", "support": [{"source": "P2", "quote": "posed by Gary Welz himself"}]}}, "does not occur"),
    ({"posed_by": {"value": "X", "support": [{"source": "P9", "quote": "The problem was posed"}]}}, "not a listed source"),
    ({"refereed": {"value": "Annals of Mathematics", "support": [{"source": "P2", "quote": "We verified the proof"}]}}, "peer-reviewed"),
    ({"posed_by": {"value": "X"}}, "supporting passage"),
    ({"novelty": "not stated"}, "unknown fields"),
])
def test_a_card_that_says_more_than_the_sources_is_refused(card, why):
    items, texts, pids = card_run()
    with pytest.raises(pv.CardRefused, match=why):
        pv.validate(card, items, texts, pids)


# --- the review packet -------------------------------------------------------------------------------------------------------------
def test_the_packet_holds_only_flagged_and_high_risk_sentences_and_withholds_private_text_unless_asked():
    p = preprint()
    p[cm.PASSAGE_KEY] = "A private transcribed passage about the zeros of the zeta function and two thirds."
    rn = make_run([p, registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    script = script_of("Let us begin with the question.", "Alpöge and Furman write that two thirds of the zeros are simple.",
                       "The argument was found by Claude, an AI model.")
    referee = {"members": ["m1", "m2"], "objections": [{"sentence": "The argument was found by Claude, an AI model.", "models": ["m1"],
                                                        "kinds": ["ai_claim_beyond_source"], "reasons": {"m1": "who found it?"}, "agreed": False}]}
    pk = rp.build(rn, "Do two thirds of the zeta zeros lie on the line?", script, referee=referee, with_text=False)
    assert [r["sentence"] for r in pk["sentences"]] == ["Alpöge and Furman write that two thirds of the zeros are simple.",
                                                        "The argument was found by Claude, an AI model."]
    assert pk["sentences"][1]["reasons"][0] == "referee" and "ai_claim" in pk["sentences"][1]["reasons"]
    ev = pk["sentences"][0]["evidence"][0]
    assert ev["private"] and "excerpt" not in ev and ev["credited"]
    full = rp.build(rn, "t", script, referee=referee, with_text=True)
    assert "excerpt" in full["sentences"][0]["evidence"][0]
    md = rp.markdown(full)
    assert md.startswith("# Review packet:") and "referee m1" in md


def test_an_episode_about_several_results_has_one_card_per_result():
    items, texts, pids = card_run()
    card = pv.validate({"results": [
        {"result": "The two-thirds result", "posed_by": {"value": "Jarred Sumner", "support": [{"source": "P2", "quote": "The problem was posed by Jarred Sumner"}]}},
        {"result": "The Lean claim", "found_by": {"value": "Alpöge, working with Claude", "support": [{"source": "P1", "quote": "I believe I have, working with Claude, discovered a proof"}]}},
    ]}, items, texts, pids)
    assert [c["result"] for c in card["results"]] == ["The two-thirds result", "The Lean claim"]
    para = pv.paragraph(card, items, pids)
    assert para.startswith("The two-thirds result\nPosed by: Jarred Sumner") and "\n\nThe Lean claim\n" in para
    with pytest.raises(pv.CardRefused, match="result 2"):
        pv.validate({"results": [{"result": "a"}, {"result": "b", "posed_by": {"value": "X", "support": [{"source": "P1", "quote": "not in it at all"}]}}]},
                    items, texts, pids)


def test_two_and_three_are_two_numbers_and_a_lost_superscript_is_read_as_a_power():
    assert [v for _, v, _ in rg.numbers_in("free groups with two and three generators")] == [2, 3]
    assert [v for _, v, _ in rg.numbers_in("one hundred and five")] == [105]
    src = registry_item(cs.PEER_REVIEWED, 1)
    src["evidence_text"] = "rate enhancements of up to 3 × 107; the best design accelerates hydrolysis by more than 108-fold"
    rn = make_run([src, registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    assert rg.check_numbers(script_of("Up to thirty million times, and over one hundred million times for the best."), rn) == []
    assert rg.check_numbers(script_of("Up to forty million times."), rn)


def test_a_run_inside_a_listed_title_is_naming_not_copying():
    rn = make_run([preprint(title="The irrationality measure of pi is at most 7.103205334137", text="The irrationality measure of pi is at most 7.1 by a new method."),
                   registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    assert not any(v["kind"] == "verbatim_run" for v in rn.checks(script_of("The preprint says the irrationality measure of pi is at most 7.103205334137.")))


# --- where the referee sits in the job --------------------------------------------------------------------------------------------------
def test_the_referee_reads_the_final_text_before_any_speech_is_requested_and_a_hold_is_recorded_as_such():
    import os
    src = open(os.path.join(os.path.dirname(cm.__file__), "services", "podcast_generation_service.py"), encoding="utf-8").read()
    final_checks = src.index("limit_metrics = await self._verify_with_union(")
    referee_call = src.index("referee_result = await hostile_referee.referee(curated_run, content['script'])")
    hold = src.index("raise hostile_referee.RefereeHold(referee_result)")
    first_speech = src.index("job_ref.update({'tts_started_at': datetime.utcnow().isoformat()})")
    assert final_checks < referee_call < hold < first_speech
    assert "'error_type': 'referee_hold'} if type(e).__name__ == 'RefereeHold'" in src
    assert "'held_script': content['script']" in src[referee_call:hold]
    assert "referee_result.advisory = supplied is not None" in src[referee_call:hold]      # a supplied script's read never holds


def test_a_whole_number_for_a_decimal_needs_about_or_a_true_bound():
    # a source with no other numbers near these (no "two thirds" in a title, which is 66.67 percent, and no "paper 7")
    rn = make_run([preprint(title="Simple zeros on the critical line", n=1, text="At least 67.25% are simple and on the critical line, and the bound is 7.103205334137."),
                   registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    nums = lambda line: [v["number"] for v in rg.check_numbers(script_of(line), rn)]
    assert nums("Sixty-seven percent are simple.") == ["sixty seven percent"]                    # bare whole number for 67.25: refused
    assert nums("More than sixty-seven percent are simple.") == []                              # 67 < 67.25 < 68
    assert nums("About sixty-seven percent are simple.") == []
    assert nums("Roughly sixty-seven percent are simple.") == []
    assert nums("Approximately sixty-seven percent are simple.") == []
    assert nums("Less than sixty-eight percent are simple.") == []                              # 67 < 67.25 < 68
    assert nums("Less than sixty-seven percent are simple.") == ["sixty seven percent"]         # false: 67.25 is not below 67
    assert nums("More than sixty-eight percent are simple.") == ["sixty eight percent"]         # false
    assert nums("About sixty-eight percent are simple.") == ["sixty eight percent"]             # 67.25 rounds to 67
    assert nums("The bound is about seven.") == [] and nums("The bound is seven.") == ["seven"]
    assert nums("More than seven, and less than eight.") == []
