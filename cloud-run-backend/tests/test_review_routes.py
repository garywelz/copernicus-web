"""The routes added for the December review gates: public statements and verification records, the list's window, the provenance card, the
Tier 2 gate before voicing, and the review packet. Offline: the same in-memory Firestore and canned confirmations as tests/test_curated_routes.py."""
from unittest.mock import patch

import curated_sources as cs
import curated_statement as cst
from tests.test_curated_routes import KEY, approved_list, client, env, gen_env, generate, item, new_list, add, routes  # noqa: F401 (fixtures)


def claude_list(fake, canned):
    """An approved list whose preprint says Claude found its argument: Tier 2."""
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1, evidence_text="The argument was found and written by Claude, an AI model, over two sessions."),
                            item(cs.PEER_REVIEWED, 2), item(cs.PEER_REVIEWED, 3)]})
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    return lid


CARD = {"found_by": {"value": "Claude", "support": [{"source": "P1", "quote": "found and written by Claude, an AI model"}]},
        "posed_by": "not stated"}


def test_a_tier_two_list_is_voiced_only_after_gary_reads_its_provenance_card(gen_env):
    fake, canned, service = gen_env
    lid = claude_list(fake, canned)
    r = generate(lid, title="Did Claude find it?")
    assert r.status_code == 409 and "provenance card" in r.json()["detail"]["message"] and r.json()["detail"]["tier"]["tier"] == 2
    put = client.put(f"/api/admin/curated/lists/{lid}/provenance", json={"card": CARD}, headers=KEY)
    assert put.status_code == 200, put.text
    sha = put.json()["card_sha256"]
    assert "Found by: Claude" in put.json()["paragraph"] and "Posed by: no listed source states it." in put.json()["paragraph"]
    assert generate(lid, title="Did Claude find it?", provenance_read="0" * 64).status_code == 409
    assert service.calls == []
    ok = generate(lid, title="Did Claude find it?", provenance_read=sha)
    assert ok.status_code == 200 and len(service.calls) == 1
    got = client.get(f"/api/admin/curated/lists/{lid}/provenance", headers=KEY).json()
    assert got["card_sha256"] == sha and got["tier"]["tier"] == 2


def test_a_card_that_says_more_than_the_sources_is_refused_by_the_route(gen_env):
    fake, canned, service = gen_env
    lid = claude_list(fake, canned)
    bad = {"found_by": {"value": "Gary", "support": [{"source": "P1", "quote": "found by Gary on a Tuesday"}]}}
    r = client.put(f"/api/admin/curated/lists/{lid}/provenance", json={"card": bad}, headers=KEY)
    assert r.status_code == 422 and "does not occur" in r.json()["detail"]


def test_a_tier_one_list_needs_no_card(gen_env):
    fake, canned, service = gen_env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PEER_REVIEWED, n) for n in (1, 2, 3)]})
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    assert generate(lid, title="Antibiotics found by deep learning").status_code == 200


def test_the_window_is_the_length_a_list_is_generated_at_when_the_request_names_none(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    assert client.post(f"/api/admin/curated/lists/{lid}/window", json={"window": "twenty minutes"}, headers=KEY).status_code == 422
    assert client.post(f"/api/admin/curated/lists/{lid}/window", json={"window": "20-30 minutes"}, headers=KEY).json()["window"] == "20-30 minutes"
    generate(lid)
    assert service.calls[-1]["duration"] == "20-30 minutes"
    generate(lid, duration="10-12 minutes")
    assert service.calls[-1]["duration"] == "10-12 minutes"


def test_statements_are_added_through_their_own_routes_and_a_record_must_name_a_listed_item(env):
    fake, canned = env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1)]})
    claim_id = fake.store[lid]["items"][0]["item_id"]

    async def fake_confirm(cls, url, title, authors, date, date_source, anchor, **kw):
        ids = {"statement_url": url}
        return {"item_id": cs.item_id(ids), "input": url, "class": cls, "added_by": "gary", "identifiers": ids, "title": title, "authors": authors,
                "year": 2026, "venue": None, "url": url, "evidence_text": "text " * 50, "approved": True,
                "confirmation": {"status": cs.CONFIRMED, "source_class": cls, "registry": cls, "sha256": "f" * 64, "title_in_document": False,
                                 "date": date, "date_source": date_source, **kw}}
    body = {"url": "https://alpo.ge/remark.pdf", "title": "Remark", "authors": ["Levent Alpöge"], "date": "2026-11-20",
            "date_source": "the Lean FRO and Mathlib Initiative statement", "anchor": "x" * 45}
    with patch.object(cst, "confirm_statement", fake_confirm):
        r = client.post(f"/api/admin/curated/lists/{lid}/public-statements", json=body, headers=KEY)
        assert r.status_code == 200 and r.json()["added"][0]["class"] == cs.PUBLIC_STATEMENT and r.json()["added"][0]["title_in_document"] is False
        rec = {**body, "url": "https://leanprover-community.github.io/blog/posts/riemann-hypothesis/", "title": "Lean verification",
               "what_checked": "the statement and the proof", "checked_by": "the Lean FRO", "checks_item_id": "not-in-list"}
        assert client.post(f"/api/admin/curated/lists/{lid}/verification-records", json=rec, headers=KEY).status_code == 422
        rec["checks_item_id"] = claim_id
        r = client.post(f"/api/admin/curated/lists/{lid}/verification-records", json=rec, headers=KEY)
        assert r.status_code == 200 and r.json()["added"][0]["class"] == cs.VERIFICATION_RECORD
    assert [i["class"] for i in fake.store[lid]["items"]] == [cs.PREPRINT, cs.PUBLIC_STATEMENT, cs.VERIFICATION_RECORD]


def test_the_review_packet_is_rebuilt_from_the_job_with_its_evidence(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    fake.other.setdefault("podcast_jobs", {})["j1"] = {
        "job_id": "j1", "curated_list_id": lid, "status": "completed",
        "result": {"title": "Is it true?", "canonical_filename": "ever-math-260099",
                   "script": "HOST: Let us start.\nEXPERT: The preprint says nine hundred designs worked."},
        "referee": {"members": ["m1", "m2"], "objections": [], "agreed": 0, "errors": {}, "hold": False}, "tier": {"tier": 1, "reasons": []}}
    r = client.get("/api/admin/curated/review-packet/j1", headers=KEY)
    assert r.status_code == 200, r.text
    pk = r.json()
    assert pk["title"] == "Is it true?" and [s["sentence"] for s in pk["sentences"]] == ["The preprint says nine hundred designs worked."]
    md = client.get("/api/admin/curated/review-packet/j1?format=markdown", headers=KEY)
    assert md.status_code == 200 and md.text.startswith("# Review packet: Is it true?")
    assert client.get("/api/admin/curated/review-packet/nope", headers=KEY).status_code == 404
