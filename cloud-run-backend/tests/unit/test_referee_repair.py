"""Follow-up of 2026-12-01: the referee's agreed objections get one repair round inside the pipeline; the packet's AI flag needs a provenance verb;
the card says "who did it is not named"; a list may carry writer notes that are approved with it."""
import json

import curated_mode as cm
import curated_script as csr
import curated_sources as cs
import provenance as pv
import review_packet as rp
from tests.unit.test_curated_pipeline import LABEL, PLAN, Writer, filler, generate
from tests.unit.test_curated_mode import approved_doc, base_items, PRIVATE
from tests.unit.test_review_gates import make_run, preprint, registry_item, record, script_of

DUBIOUS = "EXPERT: The release proves every conjecture in the field so far today."


class FixingWriter(Writer):
    """Repairs a line holding the dubious sentence, as a writer would."""

    async def __call__(self, system, user):
        if system.startswith(csr.REPAIR_SYSTEM) and "every conjecture" in user:
            title = user.split("SECTION: ", 1)[1].split(" (", 1)[0]
            section = next(s for s in PLAN if s.title == title)
            self.repairs.append(section.key)
            old = user.split("THE SECTION AS IT IS:\n", 1)[1].split("\n")
            fixed = [ln if "every conjecture" not in ln else "EXPERT: " + " ".join(f"{section.key}r{i}" for i in range(len(ln.split()) - 1)) + "."
                     for ln in old]
            return json.dumps({"dialogue": "\n".join(fixed)})
        return await super().__call__(system, user)


def judges(*reads):
    """Two fake judges; each read is (objections of judge 1, objections of judge 2), consumed in order."""
    seq = list(reads)
    state = {"n": 0}

    def make(idx):
        async def call(system, user):
            read = seq[min(state["n"] // 2, len(seq) - 1)]
            state["n"] += 1
            return json.dumps({"objections": read[idx]})
        return call
    return {"m1": make(0), "m2": make(1)}


OBJ = [{"sentence": "The release proves every conjecture in the field so far today.", "kind": "claim_beyond_sources", "reason": "no source says so", "source": "P1"}]


def bad_trust():
    return {"trust": filler(PLAN[2], line=DUBIOUS), "claims": LABEL}


def test_an_objection_both_judges_raise_is_repaired_once_and_the_repaired_script_is_read_again():
    gen, writer, _ = generate(FixingWriter(bad_trust()), referee_calls=judges((OBJ, OBJ), ([], [])))
    assert writer.repairs == ["trust"] and "every conjecture" not in gen.content["script"]
    assert gen.referee_repair_rounds == 1 and gen.referee["hold"] is False and gen.referee["first_read"]["agreed"] == 1
    assert any(r.get("check") == "referee" and r.get("kind") == "agreed_objection" for r in gen.rejections)


def test_an_agreed_objection_that_remains_after_the_repair_holds_the_episode():
    gen, writer, _ = generate(FixingWriter(bad_trust()), referee_calls=judges((OBJ, OBJ), ([{"sentence": gen_sentence(), "kind": "other", "reason": "x", "source": "none"}],
                                                                                        [{"sentence": gen_sentence(), "kind": "other", "reason": "y", "source": "none"}])))
    assert gen.referee_repair_rounds == 1 and gen.referee["hold"] is True and gen.referee["agreed"] == 1


def gen_sentence():
    # a sentence that is in every generated script: the opening section's first line
    line = filler(PLAN[0]).split("\n", 1)[0]
    return line.split(": ", 1)[1]


def test_a_single_judges_objection_never_enters_repair():
    gen, writer, _ = generate(FixingWriter(bad_trust()), referee_calls=judges((OBJ, [])))
    assert writer.repairs == [] and "every conjecture" in gen.content["script"]
    assert gen.referee_repair_rounds == 0 and gen.referee["hold"] is False and len(gen.referee["objections"]) == 1


def test_without_referee_calls_the_pipeline_runs_as_before():
    gen, writer, _ = generate(FixingWriter(bad_trust()))
    assert gen.referee is None and gen.referee_repair_rounds == 0


# --- (b) the packet flags AI claims only with a provenance verb -------------------------------------------------------------------------
def test_the_ai_flag_needs_a_provenance_verb():
    rn = make_run([preprint(), registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)])
    assert "ai_claim" not in rp.risks("Artificial intelligence is changing how researchers approach discovery.", rn)
    assert "ai_claim" in rp.risks("The argument was found and written by Claude, an AI model.", rn)
    assert "ai_claim" in rp.risks("The candidate was designed by an AI system.", rn)


# --- (c) the card's join ---------------------------------------------------------------------------------------------------------------
def test_a_formalized_value_whose_author_is_not_named_says_so():
    r = record("x")
    card = {"formalized": {"value": {"system": "Lean 4", "what_checked": "five theorems", "by_whom": "not named"}, "support": []}}
    para = pv.paragraph(card, [r], {r["item_id"]: "P1"})
    assert "Lean 4, covering five theorems, who did it is not named" in para and "by not named" not in para
    card["formalized"]["value"]["by_whom"] = "Eric Easley"
    assert "covering five theorems, by Eric Easley" in pv.paragraph(card, [r], {r["item_id"]: "P1"})


# --- (d) writer notes --------------------------------------------------------------------------------------------------------------------
def test_writer_notes_reach_the_writer_and_are_part_of_what_is_approved():
    items = base_items()
    plain = approved_doc(items)
    noted = dict(approved_doc(items), writer_notes="Give the manuscript's 'remains open' its date before the November claim.")
    noted["list_hash"] = cs.list_hash(noted["pin"], items, noted["writer_notes"])
    assert noted["list_hash"] != plain["list_hash"] and cs.list_hash(plain["pin"], items) == plain["list_hash"]
    run_ = cm.CuratedRun.from_list_doc(noted, private_texts=PRIVATE)
    assert "THE PRODUCER'S REQUIREMENTS" in run_.prompt_block() and "remains open' its date" in run_.prompt_block()
    tampered = dict(noted, writer_notes="Something else.")
    try:
        cm.CuratedRun.from_list_doc(tampered, private_texts=PRIVATE)
        raise AssertionError("a changed note must refuse the run")
    except cm.CuratedListError:
        pass


def test_ai_as_a_credited_subject_is_not_an_unlisted_source():
    import curated_attribution as ca
    router = ca.Router(make_run([preprint(), registry_item(cs.PEER_REVIEWED, 2), registry_item(cs.PEER_REVIEWED, 3)]))
    assert router.route("This iterative loop is now being replicated and enhanced by AI.").route != "unlisted_source"
    assert router.route("Zephyrine said the loop is now replicated.").route == "unlisted_source"


def test_the_writer_is_told_the_peer_review_and_specific_findings_rules():
    assert "NEVER discuss peer review, publication or validation" in csr.SHOW_RULES
    assert "without naming them as the source names them" in csr.SHOW_RULES


# --- the hold rule of 2026-12-01 ----------------------------------------------------------------------------------------------------------
import hostile_referee as hr


def _res(*sentences, agreed=True):
    return hr.RefereeResult(objections=[{"sentence": s, "models": ["m1", "m2"] if agreed else ["m1"], "kinds": ["other"], "reasons": {"m1": "x"},
                                         "agreed": agreed} for s in sentences], members=["m1", "m2"])


def test_an_objection_agreed_in_only_one_of_two_reads_does_not_hold():
    both = hr.combine(_res("Sentence one is wrong here.", "Sentence two is wrong too."), _res("Sentence one is wrong here."))
    assert [o["sentence"] for o in both.agreed] == ["Sentence one is wrong here."] and both.hold and both.reads == 2
    once = hr.combine(_res("Sentence two is wrong too."), _res("A different sentence entirely, also flagged."))
    assert once.agreed == [] and not once.hold and len(once.objections) == 2


def test_an_advisory_read_never_holds_and_the_record_keeps_its_history():
    r = _res("Sentence one is wrong here.")
    r.advisory, r.first_read, r.repair_rounds = True, {"agreed": 4, "objections": 9, "errors": {}}, 1
    assert r.agreed and not r.hold
    back = hr.RefereeResult.from_dict(r.to_dict())
    assert back.advisory and back.first_read["agreed"] == 4 and back.repair_rounds == 1 and not back.hold


def test_the_generated_path_reads_twice_and_stores_the_first_read():
    gen, writer, _ = generate(FixingWriter(bad_trust()), referee_calls=judges((OBJ, OBJ), ([], [])))
    assert gen.referee["reads"] == 2 and gen.referee["first_read"]["agreed"] == 1 and gen.referee["repair_rounds"] == 1


def test_the_openai_judge_asks_for_temperature_zero():
    sent = {}

    class R:
        status_code = 200

        def json(self):
            return {"choices": [{"finish_reason": "stop", "message": {"content": "{\"objections\": []}"}}]}

    def post(url, headers=None, json=None, timeout=None):
        sent.update(json)
        return R()
    from tests.unit.test_review_gates import run as run_loop     # its own loop: asyncio.run would clear the current one for later tests
    run_loop(hr._openai_call("m", "k", post=post)("s", "u"))
    assert sent["temperature"] == 0
