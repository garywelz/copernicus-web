"""The status sentences and their follow sentences are written by `status_sentences`, not by the writer, so the attribution check must not
test them against a source (zeta, 2026-12-03: "The page is undated; it was read on 30 November 2026." was reported as an unsupported
attribution to Clay, on a sentence no script can change). `check_numbers` already drops the same text; this is the matching behaviour for
the attribution check. Offline: the model is the scripted fake from test_curated_attribution."""
import curated_attribution as ca
import curated_mode as cm
import curated_sources as cs
import status_sentences as ss
from tests.unit.test_curated_attribution import Judge, check, make_run, routes
from tests.unit.test_curated_mode import PIN, PRIVATE, approved_doc, release_item


def undated_statement():
    """A public statement whose page carries no date of its own: its follow sentence says when WE read the page, and carries no status word."""
    ids = {"statement_url": "https://www.example.org/problem/"}
    return {"item_id": cs.item_id(ids), "input": ids["statement_url"], "class": cs.PUBLIC_STATEMENT, "added_by": "gary", "identifiers": ids,
            "title": "A problem page", "authors": ["Example Institute"], "year": 2026, "venue": None, "url": ids["statement_url"],
            "date": "2026-11-30", "evidence_text": "The page describes the problem and lists it as Active.",
            "confirmation": {"status": cs.CONFIRMED, "source_class": cs.PUBLIC_STATEMENT, "registry": "public_statement", "undated": True,
                             "date": "2026-11-30", "sha256": "c" * 64, "confirmed_at": "2026-11-30T00:00:00Z"},
            "relevance_score": None, "approved": True}


def run_with_undated_statement():
    items = [release_item(), release_item(title="A second release", path="preprints/Two", family="379"), undated_statement()]
    return cm.CuratedRun.from_list_doc(approved_doc(items), private_texts=PRIVATE)


def code_sentences(run):
    """Every sentence status_sentences writes for this run: the clause as a sentence, and the follow sentence where there is one."""
    out = []
    for r in ss.required(run):
        if r.get("sentence"):
            out.append(r["sentence"])
        if r.get("follow"):
            out.append(r["follow"])
    return out


def test_the_run_has_a_follow_sentence_with_no_status_vocabulary():
    # the shape of the bug: the router sends a sentence to the status route on its status words, and a follow sentence carries none
    run = run_with_undated_statement()
    follows = [r["follow"] for r in ss.required(run) if r.get("follow")]
    assert follows, "this fixture should have at least one follow sentence"
    assert any(not ca._STATUS_CUE.search(f) for f in follows)


def test_a_follow_sentence_is_never_judged():
    run = run_with_undated_statement()
    follow = next(r["follow"] for r in ss.required(run) if r.get("follow") and not ca._STATUS_CUE.search(r["follow"]))
    script = f"EXPERT: {follow}\nEXPERT: The zeros march up the critical strip."
    judge = Judge({follow: {"verdict": "unsupported", "reason": "the source does not say when the page was read"}})
    result, judge = check(script, judge=judge, run=run)
    assert follow not in routes(result), "the follow sentence reached the router"
    assert not [v for v in result.violations if follow in str(v)], result.violations
    assert follow not in "".join(u for _, u in judge.calls), "the follow sentence was sent to the model"


def test_an_ordinary_sentence_is_still_judged():
    script = "EXPERT: Quanta reports that experts largely agree."
    result, judge = check(script)
    assert routes(result), "ordinary sentences must still be routed"
    assert any("Quanta" in u for _, u in judge.calls) or result.routing


def test_only_the_code_text_is_removed_from_a_mixed_sentence():
    # a clause sits inside the sentence that introduces the claim; the rest of that sentence is the writer's and stays
    run = run_with_undated_statement()
    req = next(r for r in ss.required(run))
    mixed = f"The manuscript, which {req['clause']}, is the one at issue here and it matters."
    kept = ca.cc.split_sentences(ca.cc.dialogue_text(__import__("review_gates")._strip_code_sentences("EXPERT: " + mixed, run)))
    assert kept, "the writer's words should survive"
    assert req["clause"] not in " ".join(kept)
    assert "is the one at issue here" in " ".join(kept)


def test_every_code_sentence_is_stripped():
    from review_gates import _strip_code_sentences
    run = run_with_undated_statement()
    script = "EXPERT: " + " ".join(code_sentences(run)) + "\nEXPERT: And that is the state of it."
    left = _strip_code_sentences(script, run)
    for r in ss.required(run):
        assert r["clause"] not in left
        if r.get("follow"):
            assert r["follow"] not in left
    assert "And that is the state of it." in left
