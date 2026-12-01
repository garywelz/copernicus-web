"""The admin routes for curated source lists (design §3): admin key on every route, the whole lifecycle, freezing, and the failure paths.
Offline: Firestore is an in-memory fake and the confirmations are canned (they are tested in tests/unit/test_curated_sources.py)."""
from unittest.mock import MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

with patch('config.database.db', MagicMock()):
    from endpoints.curated import routes
    from endpoints.curated.routes import router

import curated_sources as cs
import curated_web_release as cwr
import openai_math_index as omi
import paper_confirmation as pc
from utils import auth

app = FastAPI()
app.include_router(router)
client = TestClient(app, raise_server_exceptions=False)
KEY = {"X-Admin-API-Key": "test-key"}


# --- fakes ---------------------------------------------------------------------------------------------------------------
class Snap:
    def __init__(self, data):
        self._d, self.exists = data, data is not None

    def to_dict(self):
        import copy
        return copy.deepcopy(self._d) if self._d is not None else None


class Ref:
    def __init__(self, store, doc_id):
        self.store, self.doc_id = store, doc_id

    def get(self, transaction=None):
        return Snap(self.store.get(self.doc_id))

    def set(self, data, **kw):
        import copy
        self.store[self.doc_id] = copy.deepcopy(data)

    def delete(self):
        self.store.pop(self.doc_id, None)


class FakeDB:
    def __init__(self):
        self.store = {}          # curated_source_lists
        self.other = {}          # every other collection, by name (podcast_jobs)

    def collection(self, name):
        db = self
        store = db.store if name == routes.COLLECTION else db.other.setdefault(name, {})

        class Col:
            def document(self_c, doc_id):
                return Ref(store, doc_id)

            def stream(self_c):
                return [type("D", (), {"to_dict": lambda s, d=d: d})() for d in store.values()]
        return Col()

    def transaction(self):
        return object()


class Txn:
    def set(self, ref, data):
        ref.set(data)


def fake_run(fn, *args):
    return fn(Txn(), *args)


def item(cls, n, status=cs.CONFIRMED, approved=True, **extra):
    ids = {"doi": f"10.1000/{cls}{n}"}
    base = {"item_id": cs.item_id(ids), "input": f"in{n}", "class": cls, "added_by": "gary", "identifiers": ids, "title": f"Title {cls} {n}",
            "authors": [], "year": 2025, "venue": None, "url": "u", "evidence_text": f"evidence {n}",
            "confirmation": {"status": status, "source_class": cls}, "relevance_score": None, "approved": approved}
    base.update(extra)
    return base


def refused(raw, reason="not_found"):
    return {"item_id": None, "input": raw, "class": None, "added_by": "gary",
            "confirmation": {"status": cs.REFUSED, "reason": reason, "detail": "", "directories": []}, "approved": False}


@pytest.fixture
def env():
    fake = FakeDB()
    canned = {}

    async def fake_confirm(raw, commit, http_get=None, fetch=None):
        v = canned[raw]
        if isinstance(v, Exception):
            raise v
        return v
    with patch.object(routes, "db", fake), patch.object(routes, "_run_in_transaction", fake_run), \
         patch.object(auth, "get_admin_api_key", return_value="test-key"), patch.object(cs, "confirm_pasted", fake_confirm):
        yield fake, canned


def new_list(**body):
    r = client.post("/api/admin/curated/lists", json={"title": "Series one", **body}, headers=KEY)
    assert r.status_code == 200, r.text
    return r.json()["list_id"]


def add(list_id, canned, raws_to_items):
    canned.update(raws_to_items)
    return client.post(f"/api/admin/curated/lists/{list_id}/items", json={"items": list(raws_to_items)}, headers=KEY)


# --- admin key on every route ---------------------------------------------------------------------------------------------------------
def test_every_route_on_the_router_needs_the_admin_key():
    routes_ = [r for r in router.routes if hasattr(r, "methods")]
    assert len(routes_) == 29       # + release text (2), + a chapter, + a journal article with its passage, + attach and clear a passage (2),
    # + a public statement, + a verification record, + the window, + the provenance card (set and read), + the review packet, + writer notes
    with patch.object(auth, "get_admin_api_key", return_value="test-key"), patch.object(routes, "db", FakeDB()):
        for r in routes_:
            path = r.path.replace("{list_id}", "L").replace("{item_id}", "I")
            for method in r.methods:
                none = client.request(method, path, json={})
                wrong = client.request(method, path, json={}, headers={"X-Admin-API-Key": "wrong"})
                assert none.status_code == 401, (method, path)
                assert wrong.status_code == 403, (method, path)


def test_a_key_in_the_query_string_does_not_work():
    with patch.object(auth, "get_admin_api_key", return_value="test-key"), patch.object(routes, "db", FakeDB()):
        assert client.get("/api/admin/curated/lists?admin_key=test-key").status_code == 401


def test_without_a_configured_key_the_routes_are_closed():
    with patch.object(auth, "get_admin_api_key", return_value=None), patch.object(routes, "db", FakeDB()):
        assert client.get("/api/admin/curated/lists", headers=KEY).status_code == 503


def test_a_route_added_without_the_dependency_would_be_caught():
    deps = [d.dependency for d in router.dependencies]
    assert auth.verify_admin_api_key in deps


# --- creating a list -------------------------------------------------------------------------------------------------------------------
def test_a_new_list_is_a_draft_pinned_to_the_default_commit(env):
    fake, _ = env
    lid = new_list(topic="OpenAI mathematics release")
    doc = fake.store[lid]
    assert doc["status"] == "draft" and doc["pin"] == {"repo": "openai/math", "commit": omi.DEFAULT_COMMIT} and doc["items"] == []
    assert doc["list_hash"] is None and doc["created_by"] == "admin"


def test_a_given_pin_must_be_a_full_commit_id(env):
    assert client.post("/api/admin/curated/lists", json={"title": "x", "pin_commit": "main"}, headers=KEY).status_code == 422
    assert client.post("/api/admin/curated/lists", json={"title": "x", "pin_commit": "7ef5c0cc5"}, headers=KEY).status_code == 422
    ok = client.post("/api/admin/curated/lists", json={"title": "x", "pin_commit": "A" * 40}, headers=KEY)
    assert ok.status_code == 200 and ok.json()["pin"]["commit"] == "a" * 40


def test_title_is_required_and_bounded(env):
    for body in ({}, {"title": ""}, {"title": "x" * 201}):
        assert client.post("/api/admin/curated/lists", json=body, headers=KEY).status_code == 422


# --- adding items -----------------------------------------------------------------------------------------------------------------------
def test_confirmed_items_are_stored_and_refused_ones_are_reported_but_not_stored(env):
    fake, canned = env
    lid = new_list()
    r = add(lid, canned, {"a": [item(cs.PREPRINT, 1)], "b": [refused("b", "not_found")], "c": [item(cs.PEER_REVIEWED, 2)]})
    body = r.json()
    assert r.status_code == 200 and len(body["added"]) == 2 and len(body["refused"]) == 1
    assert body["refused"][0]["reason"] == "not_found" and body["refused"][0]["input"] == "b"
    assert len(fake.store[lid]["items"]) == 2 and fake.store[lid]["refused"][0]["reason"] == "not_found"


def test_a_duplicate_is_refused_as_a_duplicate(env):
    fake, canned = env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1)]})
    r = add(lid, canned, {"a2": [item(cs.PREPRINT, 1)]})
    assert r.json()["added"] == [] and r.json()["refused"][0]["reason"] == "duplicate" and len(fake.store[lid]["items"]) == 1


def test_an_unreachable_registry_or_repository_adds_nothing_and_is_503(env):
    fake, canned = env
    lid = new_list()
    r = add(lid, canned, {"ok": [item(cs.PREPRINT, 1)], "down": pc.RegistryUnavailable(["crossref"])})
    assert r.status_code == 503 and fake.store[lid]["items"] == []
    r = add(lid, canned, {"ok2": [item(cs.PREPRINT, 2)], "repo": omi.RepoUnavailable("rate limited")})
    assert r.status_code == 503 and fake.store[lid]["items"] == []


def test_a_list_holds_at_most_sixty_items(env):
    fake, canned = env
    lid = new_list()
    for start in range(0, 60, 30):
        r = add(lid, canned, {f"x{n}": [item(cs.PREPRINT, n)] for n in range(start, start + 30)})
        assert r.status_code == 200
    r = add(lid, canned, {"one more": [item(cs.PREPRINT, 999)]})
    assert r.status_code == 409 and len(fake.store[lid]["items"]) == 60


def test_the_request_is_bounded(env):
    lid = new_list()
    assert client.post(f"/api/admin/curated/lists/{lid}/items", json={"items": []}, headers=KEY).status_code == 422
    assert client.post(f"/api/admin/curated/lists/{lid}/items", json={"items": ["x"] * 41}, headers=KEY).status_code == 422


def test_an_unknown_list_is_404(env):
    assert client.get("/api/admin/curated/lists/nope", headers=KEY).status_code == 404
    assert client.post("/api/admin/curated/lists/nope/approve", headers=KEY).status_code == 404
    assert client.post("/api/admin/curated/lists/nope/items", json={"items": ["x"]}, headers=KEY).status_code == 404


# --- striking and overriding -------------------------------------------------------------------------------------------------------------
def test_an_item_can_be_struck_from_a_draft(env):
    fake, canned = env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1), item(cs.PREPRINT, 2)]})
    iid = fake.store[lid]["items"][0]["item_id"]
    assert client.delete(f"/api/admin/curated/lists/{lid}/items/{iid}", headers=KEY).status_code == 200
    assert [i["item_id"] for i in fake.store[lid]["items"]] != [iid] and len(fake.store[lid]["items"]) == 1
    assert client.delete(f"/api/admin/curated/lists/{lid}/items/{iid}", headers=KEY).status_code == 404


def test_the_only_class_change_allowed_is_peer_reviewed_to_preprint(env):
    fake, canned = env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PEER_REVIEWED, 1), item(cs.PREPRINT, 2), item(cs.COMPANY_RELEASE, 3)]})
    pr, pre, co = [i["item_id"] for i in fake.store[lid]["items"]]
    url = lambda iid: f"/api/admin/curated/lists/{lid}/items/{iid}/class"
    assert client.put(url(pr), json={"source_class": "preprint"}, headers=KEY).status_code == 200
    assert fake.store[lid]["items"][0]["class"] == "preprint"
    for iid, target in ((pre, "peer_reviewed"), (co, "preprint"), (pre, "company_release"), (pre, "commentary"), (pr, "peer_reviewed"), (pre, "bogus")):
        r = client.put(url(iid), json={"source_class": target}, headers=KEY)
        assert r.status_code == 422, (iid, target)
    assert [i["class"] for i in fake.store[lid]["items"]] == ["preprint", "preprint", "company_release"]


def test_an_override_on_a_missing_item_is_404(env):
    lid = new_list()
    assert client.put(f"/api/admin/curated/lists/{lid}/items/none/class", json={"source_class": "preprint"}, headers=KEY).status_code == 404


# --- approving and freezing ----------------------------------------------------------------------------------------------------------------
def test_approval_needs_three_confirmed_non_commentary_sources_and_commentary_never_counts(env):
    fake, canned = env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1), item(cs.PEER_REVIEWED, 2)]})
    r = client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY)
    assert r.status_code == 422 and r.json()["detail"]["counts"]["non_commentary"] == 2
    add(lid, canned, {"c": [item(cs.COMMENTARY, 3, approved=True), item(cs.COMMENTARY, 4), item(cs.COMMENTARY, 5)]})
    r = client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY)
    assert r.status_code == 422 and fake.store[lid]["status"] == "draft" and fake.store[lid]["list_hash"] is None


def test_unconfirmed_items_block_approval_until_they_are_removed(env):
    fake, canned = env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1), item(cs.PEER_REVIEWED, 2), item(cs.COMPANY_RELEASE, 3),
                            item(cs.COMMENTARY, 4, status=cs.PENDING, approved=False)]})
    r = client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY)
    assert r.status_code == 409 and len(r.json()["detail"]["items"]) == 1
    pending = r.json()["detail"]["items"][0]
    client.delete(f"/api/admin/curated/lists/{lid}/items/{pending}", headers=KEY)
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200


def ready_list(canned):
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1), item(cs.PEER_REVIEWED, 2), item(cs.COMPANY_RELEASE, 3)]})
    return lid


def test_approval_freezes_the_list_with_a_hash_and_nothing_can_change_afterwards(env):
    fake, canned = env
    lid = ready_list(canned)
    r = client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY)
    assert r.status_code == 200 and r.json()["status"] == "approved" and len(r.json()["list_hash"]) == 64
    doc = fake.store[lid]
    assert doc["status"] == "approved" and doc["list_hash"] == r.json()["list_hash"] and doc["approved_at"]
    assert doc["list_hash"] == cs.list_hash(doc["pin"], doc["items"])
    frozen = client.get(f"/api/admin/curated/lists/{lid}", headers=KEY).json()
    iid = frozen["items"][0]["item_id"]
    attempts = [client.post(f"/api/admin/curated/lists/{lid}/items", json={"items": ["a"]}, headers=KEY),
                client.delete(f"/api/admin/curated/lists/{lid}/items/{iid}", headers=KEY),
                client.put(f"/api/admin/curated/lists/{lid}/items/{iid}/class", json={"source_class": "preprint"}, headers=KEY),
                client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY)]
    assert [a.status_code for a in attempts] == [409] * 4
    assert fake.store[lid]["list_hash"] == r.json()["list_hash"]
    assert client.get(f"/api/admin/curated/lists/{lid}", headers=KEY).json()["items"] == frozen["items"]


def test_the_hash_changes_when_a_draft_is_edited_before_approval(env):
    fake, canned = env
    a, b = ready_list(canned), ready_list(canned)
    iid = fake.store[b]["items"][0]["item_id"]
    client.delete(f"/api/admin/curated/lists/{b}/items/{iid}", headers=KEY)
    add(b, canned, {"d": [item(cs.PREPRINT, 7)]})
    ha = client.post(f"/api/admin/curated/lists/{a}/approve", headers=KEY).json()["list_hash"]
    hb = client.post(f"/api/admin/curated/lists/{b}/approve", headers=KEY).json()["list_hash"]
    assert ha != hb


def test_a_failed_approval_writes_nothing(env):
    fake, canned = env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1)]})
    before = dict(fake.store[lid])
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 422
    after = fake.store[lid]
    assert (after["status"], after["list_hash"], after["items"]) == (before["status"], before["list_hash"], before["items"])


# --- reading ---------------------------------------------------------------------------------------------------------------------------------
def test_reading_a_list_shows_the_minimum_status(env):
    fake, canned = env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1)]})
    doc = client.get(f"/api/admin/curated/lists/{lid}", headers=KEY).json()
    assert doc["minimum"] == {"required": 3, "met": False, "counts": {**doc["minimum"]["counts"]}} and doc["minimum"]["counts"]["non_commentary"] == 1


def test_the_index_lists_lists_without_their_items(env):
    fake, canned = env
    lid = ready_list(canned)
    r = client.get("/api/admin/curated/lists", headers=KEY).json()["lists"]
    assert len(r) == 1 and r[0]["list_id"] == lid and r[0]["items"] == 3 and "items_detail" not in r[0]


# --- no logging of what Gary pastes -----------------------------------------------------------------------------------------------------------
def test_pasted_text_is_not_written_to_the_log(env):
    fake, canned = env
    lid = new_list()
    with patch.object(routes, "structured_logger") as log:
        add(lid, canned, {"https://example.org/very-private-looking-link": [refused("https://example.org/very-private-looking-link")]})
    assert "very-private-looking-link" not in repr(log.mock_calls)


# --- generating one private episode from an approved list ---------------------------------------------------------------------------------
from endpoints.curated.routes import GenerateCuratedEpisode  # noqa: E402
import curated_mode  # noqa: E402


class FakeService:
    def __init__(self, db_, fail=None):
        self.calls, self.db, self.fail = [], db_, fail

    async def run_curated_generation_job(self, job_id, list_doc, request, subscriber_id=None, private_texts=None, title=None, supplied=None):
        self.supplied = getattr(self, "supplied_all", []) + [supplied]
        self.supplied_all = self.supplied
        self.titles = getattr(self, "titles", []) + [title]
        self.private_texts = private_texts
        self.calls.append({"job_id": job_id, "list_id": list_doc["list_id"], "topic": request.topic, "category": request.category,
                           "duration": request.duration, "subscriber_id": subscriber_id})
        job = self.db.other["podcast_jobs"][job_id]
        # a job that completes has media: `generated` is now reported from the job's own result, not from the checks passing
        job.update({"status": self.fail or "completed", "error_type": "curated_check_failed" if self.fail else None,
                    "curated_run": {"mode": "curated_sources", "published": False},
                    **({} if self.fail else {"tts_characters": 42,
                                             "result": {"canonical_filename": "ever-math-260099",
                                                        "audio_url": "https://storage.googleapis.com/regal-scholar-453620-r7-podcast-storage/"
                                                                     "audio/ever-math-260099.mp3"}})})
        self.db.other["podcast_jobs"][job_id] = job


def approved_list(fake, canned):
    lid = ready_list(canned)
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    return lid


@pytest.fixture
def gen_env(env):
    fake, canned = env
    service = FakeService(fake)
    with patch.object(routes, "_get_service", return_value=service), patch.object(routes, "resolve_generation_subscriber_id", return_value="admin-id"):
        yield fake, canned, service


def generate(lid, **body):
    return client.post("/api/admin/curated/generate", json={"list_id": lid, **body}, headers=KEY)


def test_generation_makes_one_private_job_from_an_approved_list_and_publishes_nothing(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    fake.store[lid]["topic"] = "OpenAI mathematics release"
    r = generate(lid, duration="15-20 minutes")
    assert r.status_code == 200 and r.json()["published"] is False and r.json()["status"] == "completed"
    jid = r.json()["job_id"]
    job = fake.other["podcast_jobs"][jid]
    assert job["submitted_to_rss"] is False and job["mode"] == "curated_sources" and job["curated_list_id"] == lid and job["subscriber_id"] == "admin-id"
    assert service.calls == [{"job_id": jid, "list_id": lid, "topic": "OpenAI mathematics release", "category": "Mathematics",
                              "duration": "15-20 minutes", "subscriber_id": "admin-id"}]
    assert fake.store[lid]["jobs"] == [jid]


def test_generation_refuses_a_list_that_is_not_approved_or_has_changed_before_any_job_exists(gen_env):
    fake, canned, service = gen_env
    draft = new_list()
    r = generate(draft)
    assert r.status_code == 409 and "not approved" in r.json()["detail"]
    lid = approved_list(fake, canned)
    fake.store[lid]["items"][0]["title"] = "edited after approval"
    r = generate(lid)
    assert r.status_code == 409 and "no longer matches" in r.json()["detail"]
    assert service.calls == [] and fake.other.get("podcast_jobs", {}) == {}


def test_generation_for_an_unknown_list_or_without_a_service(gen_env):
    fake, canned, service = gen_env
    assert generate("nope").status_code == 404
    lid = approved_list(fake, canned)
    with patch.object(routes, "_get_service", return_value=None):
        assert generate(lid).status_code == 503
    assert fake.other.get("podcast_jobs", {}) == {}


def test_a_failed_generation_is_reported_with_its_error_type_and_still_not_published(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    service.fail = "failed"
    r = generate(lid)
    assert r.status_code == 200 and r.json()["status"] == "failed" and r.json()["error_type"] == "curated_check_failed" and r.json()["published"] is False


def test_the_request_is_bounded(gen_env):
    assert client.post("/api/admin/curated/generate", json={}, headers=KEY).status_code == 422
    assert client.post("/api/admin/curated/generate", json={"list_id": ""}, headers=KEY).status_code == 422
    assert client.post("/api/admin/curated/generate", json={"list_id": "x", "duration": "x" * 41}, headers=KEY).status_code == 422


# --- pasted commentary: the private store, no text in the list, checked-by ----------------------------------------------------------------------
PASTE = ("Several mathematicians told the magazine that the release is remarkable but that the claims need careful checking by experts, and "
         "that the formalizations may state weaker results than the papers do. One of them said the Exponential Time Hypothesis result "
         "had already been examined by a working group of complexity theorists.")
PRIVATE_COLLECTION = routes.PRIVATE_COLLECTION


def commentary_body(**kw):
    body = {"title": "Mathematicians react", "outlet": "Example Magazine", "authors": ["A. Reporter"], "date": "2026-10-28",
            "url": "https://example.org/story", "text": PASTE}
    body.update(kw)
    return body


def paste(lid, **kw):
    return client.post(f"/api/admin/curated/lists/{lid}/commentary", json=commentary_body(**kw), headers=KEY)


def test_pasted_commentary_goes_to_the_private_store_and_never_into_the_list(env):
    fake, canned = env
    lid = new_list()
    r = paste(lid, fetch_refused="robots_disallow")
    assert r.status_code == 200 and r.json()["text_chars"] == len(PASTE) and r.json()["limits"][0]["reason"] == "robots_disallow"
    iid = r.json()["added"]["item_id"]
    item = fake.store[lid]["items"][0]
    assert item["class"] == "commentary" and item["evidence_text"] is None and item["confirmation"]["mode"] == "pasted"
    assert PASTE[:40] not in repr(fake.store[lid])                          # not in the list document
    stored = fake.other[PRIVATE_COLLECTION][f"{lid}__{iid}"]
    assert stored["text"] == PASTE and stored["text_sha256"] == item["text_sha256"]
    assert PASTE[:40] not in client.get(f"/api/admin/curated/lists/{lid}", headers=KEY).text            # nor in anything the list route returns
    assert PASTE[:40] not in client.get("/api/admin/curated/lists", headers=KEY).text
    assert PASTE[:40] not in r.text                                                                     # nor in the answer to the paste itself


def test_the_producer_can_read_back_what_was_stored(env):
    fake, canned = env
    lid = new_list()
    iid = paste(lid).json()["added"]["item_id"]
    r = client.get(f"/api/admin/curated/lists/{lid}/commentary/{iid}", headers=KEY)
    assert r.status_code == 200 and r.json()["text"] == PASTE and r.json()["chars"] == len(PASTE)
    assert client.get(f"/api/admin/curated/lists/{lid}/commentary/nope", headers=KEY).status_code == 404


def test_a_pending_address_is_completed_by_pasting_text_for_it(env):
    fake, canned = env
    lid = new_list()
    pending = item("commentary", 9, status=cs.PENDING, approved=False, identifiers={"url": "https://example.org/story"})
    pending["item_id"] = cs.item_id({"url": "https://example.org/story"})
    fake.store[lid]["items"].append(pending)
    r = paste(lid)
    assert r.status_code == 200
    items = fake.store[lid]["items"]
    assert len(items) == 1 and items[0]["confirmation"]["status"] == cs.CONFIRMED and items[0]["approved"] is True


def test_the_same_commentary_cannot_be_added_twice_and_a_frozen_list_takes_none(env):
    fake, canned = env
    lid = new_list()
    assert paste(lid).status_code == 200
    assert paste(lid).status_code == 409 and len(fake.store[lid]["items"]) == 1
    ready = ready_list(canned)
    assert client.post(f"/api/admin/curated/lists/{ready}/approve", headers=KEY).status_code == 200
    r = paste(ready)
    assert r.status_code == 409 and fake.other.get(PRIVATE_COLLECTION, {}) == {k: v for k, v in fake.other.get(PRIVATE_COLLECTION, {}).items() if k.startswith(lid)}


def test_a_list_frozen_between_the_check_and_the_write_takes_no_paste_and_keeps_no_text(env):
    fake, canned = env
    lid = new_list()
    real = routes._private_ref

    def freezing(list_id, item_id):                 # runs after the first check of the list and before the write to it
        fake.store[list_id]["status"] = "approved"
        return real(list_id, item_id)
    with patch.object(routes, "_private_ref", freezing):
        r = paste(lid)
    assert r.status_code == 409 and fake.store[lid]["items"] == [] and fake.other.get(PRIVATE_COLLECTION, {}) == {}


def test_a_failed_paste_leaves_no_text_behind(env):
    fake, canned = env
    lid = new_list()
    fake.store[lid]["status"] = "approved"
    assert paste(lid).status_code == 409
    assert fake.other.get(PRIVATE_COLLECTION, {}) == {}


@pytest.mark.parametrize("kw", [dict(text="too short"), dict(date="2026-02-30"), dict(url="ftp://example.org/x"), dict(fetch_refused="no reason"),
                                dict(approved_quotes=["a quotation that is certainly not in the pasted text at all"]), dict(title="")])
def test_a_bad_paste_is_refused_and_stores_nothing(env, kw):
    fake, canned = env
    lid = new_list()
    assert paste(lid, **kw).status_code == 422
    assert fake.store[lid]["items"] == [] and fake.other.get(PRIVATE_COLLECTION, {}) == {}


def test_striking_commentary_removes_its_private_text(env):
    fake, canned = env
    lid = new_list()
    iid = paste(lid).json()["added"]["item_id"]
    assert fake.other[PRIVATE_COLLECTION]
    assert client.delete(f"/api/admin/curated/lists/{lid}/items/{iid}", headers=KEY).status_code == 200
    assert fake.other[PRIVATE_COLLECTION] == {} and fake.store[lid]["items"] == []


def release(n=3):
    return item("company_release", n, result_status="unverified", status_basis={"commit": "c"}, venue=None,
                title="The Exponential Time Hypothesis is False")


def commentary_list(fake, canned, status="unverified"):
    lid = new_list()
    add(lid, canned, {"a": [item("preprint", 1), item("peer_reviewed", 2), release()]})
    fake.store[lid]["items"][2]["result_status"] = status
    cid = paste(lid).json()["added"]["item_id"]
    return lid, fake.store[lid]["items"][2]["item_id"], cid


def test_checked_by_experts_needs_a_sentence_from_a_commentary_source_in_the_list(env):
    fake, canned = env
    lid, rid, cid = commentary_list(fake, canned)
    base = f"/api/admin/curated/lists/{lid}/items/{rid}/checked-by"
    quote = "had already been examined by a working group of complexity theorists"
    assert client.put(base, json={"commentary_item_id": cid, "quote": "a sentence that is not in the commentary at all, plainly"}, headers=KEY).status_code == 422
    assert client.put(base, json={"commentary_item_id": "nope", "quote": quote}, headers=KEY).status_code == 422
    assert fake.store[lid]["items"][2]["result_status"] == "unverified"
    r = client.put(base, json={"commentary_item_id": cid, "quote": quote}, headers=KEY)
    assert r.status_code == 200
    it = fake.store[lid]["items"][2]
    assert it["result_status"] == "checked_by_experts" and it["checked_by"] == "Example Magazine"
    assert it["status_basis"]["checked_by"] == {"commentary_item_id": cid, "quote": quote, "previous_status": "unverified"}


def test_checked_by_is_refused_for_the_wrong_kind_of_item_and_for_a_withdrawn_manuscript(env):
    fake, canned = env
    lid, rid, cid = commentary_list(fake, canned, status="withdrawn")
    quote = "had already been examined by a working group of complexity theorists"
    assert client.put(f"/api/admin/curated/lists/{lid}/items/{rid}/checked-by", json={"commentary_item_id": cid, "quote": quote}, headers=KEY).status_code == 422
    paper = fake.store[lid]["items"][0]["item_id"]
    assert client.put(f"/api/admin/curated/lists/{lid}/items/{paper}/checked-by", json={"commentary_item_id": cid, "quote": quote}, headers=KEY).status_code == 422
    assert client.put(f"/api/admin/curated/lists/{lid}/items/{rid}/checked-by", json={"commentary_item_id": paper, "quote": quote}, headers=KEY).status_code == 422


def test_clearing_checked_by_restores_the_previous_status_and_the_hash_follows_the_status(env):
    fake, canned = env
    lid, rid, cid = commentary_list(fake, canned, status="has_lean_formalization")
    quote = "had already been examined by a working group of complexity theorists"
    before = cs.list_hash(fake.store[lid]["pin"], fake.store[lid]["items"])
    client.put(f"/api/admin/curated/lists/{lid}/items/{rid}/checked-by", json={"commentary_item_id": cid, "quote": quote}, headers=KEY)
    during = cs.list_hash(fake.store[lid]["pin"], fake.store[lid]["items"])
    assert during != before
    r = client.delete(f"/api/admin/curated/lists/{lid}/items/{rid}/checked-by", headers=KEY)
    assert r.status_code == 200 and fake.store[lid]["items"][2]["result_status"] == "has_lean_formalization" and "checked_by" not in fake.store[lid]["items"][2]
    assert cs.list_hash(fake.store[lid]["pin"], fake.store[lid]["items"]) == before
    assert client.delete(f"/api/admin/curated/lists/{lid}/items/{rid}/checked-by", headers=KEY).status_code == 404


def test_checked_by_cannot_be_changed_on_a_frozen_list(env):
    fake, canned = env
    lid, rid, cid = commentary_list(fake, canned)
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    quote = "had already been examined by a working group of complexity theorists"
    assert client.put(f"/api/admin/curated/lists/{lid}/items/{rid}/checked-by", json={"commentary_item_id": cid, "quote": quote}, headers=KEY).status_code == 409


def test_generation_loads_the_private_text_for_the_run(gen_env):
    fake, canned, service = gen_env
    lid = ready_list(canned)
    cid = paste(lid).json()["added"]["item_id"]
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    r = generate(lid)
    assert r.status_code == 200
    assert service.private_texts == {cid: PASTE}


def test_generation_refuses_when_the_private_text_has_gone_missing(gen_env):
    fake, canned, service = gen_env
    lid = ready_list(canned)
    cid = paste(lid).json()["added"]["item_id"]
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    fake.other[PRIVATE_COLLECTION].clear()
    r = generate(lid)
    assert r.status_code == 409 and "private store" in r.json()["detail"] and service.calls == []


def test_the_pasted_text_never_appears_in_a_log_line(env):
    fake, canned = env
    lid = new_list()
    with patch.object(routes, "structured_logger") as log:
        paste(lid)
    assert PASTE[:30] not in repr(log.mock_calls)


# --- the script-only dry run ------------------------------------------------------------------------------------------------------------------------
import curated_pipeline  # noqa: E402
import curated_script  # noqa: E402


def stub_generation(**over):
    async def fake(request, context, check_llm, writer_llm, job_id="", on_rejection=None, with_metadata=True, sleep=None, referee_calls=None):
        fake.args = {"topic": request.topic, "duration": request.duration, "level": request.expertise_level, "title": context.curated.title,
                     "with_metadata": with_metadata, "job_id": job_id, "on_rejection": on_rejection}
        return curated_pipeline.CuratedGeneration(
            content={"title": "T", "script": "HOST: Hello there.\nEXPERT: Hi.", "description": "D", "keywords": []}, naming_result=None,
            naming_attempts=[{"attempt": 1}], rejections=[{"check": "x"}], trace=[{"stage": "write"}], sections={"opening": "HOST: Hello there.", "closing": "EXPERT: Hi."},
            notes=[{"pid": "P4", "claim": "a note"}], plan=[{"key": "opening", "budget": 3}])
    fake.args = None
    return fake


def dry_run(lid, **body):
    return client.post("/api/admin/curated/dry-run", json={"list_id": lid, **body}, headers=KEY)


def test_a_dry_run_returns_the_script_and_the_checks_and_writes_nothing(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    fake.store[lid]["topic"] = "OpenAI mathematics release"
    before = repr(fake.store)
    stub = stub_generation()
    with patch.object(curated_pipeline, "generate_curated_content", stub), patch("utils.api_keys.get_google_api_key", return_value="k"), \
         patch.object(curated_mode.CuratedRun, "confirmed_papers", lambda self: []):
        r = dry_run(lid, duration="8-10 minutes", expertise_level="general", title="My title")
    body = r.json()
    assert r.status_code == 200 and body["status"] == "ok" and body["dry_run"] is True and body["published"] is False and body["written"] == "nothing"
    assert body["script"].startswith("HOST: Hello") and body["words"] == 5 and body["tts_characters"] == len(body["script"]) and body["notes"] and body["checks"] and body["trace"]
    assert body["limits"] == {"min_words": 960, "max_words": 1200} and body["list_hash"] == fake.store[lid]["list_hash"]
    assert stub.args["duration"] == "8-10 minutes" and stub.args["level"] == "general" and stub.args["title"] == "My title" and stub.args["on_rejection"] is None
    assert repr(fake.store) == before                                          # the list is not touched: no job id appended
    assert fake.other.get("podcast_jobs", {}) == {} and service.calls == []     # no job record, and the generation service is never called (no audio, no media)


def test_a_dry_run_that_fails_closed_returns_the_evidence_instead_of_an_error(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)

    async def failing(*a, **k):
        raise curated_script.ScriptRepairFailed([{"check": "status_wording", "kind": "forbidden_term", "find": "It was verified.", "message": "m", "raw": {"x": 1}}])
    with patch.object(curated_pipeline, "generate_curated_content", failing), patch("utils.api_keys.get_google_api_key", return_value="k"), \
         patch.object(curated_mode.CuratedRun, "confirmed_papers", lambda self: []):
        r = dry_run(lid)
    body = r.json()
    assert r.status_code == 200 and body["status"] == "failed" and body["error_type"] == "ScriptRepairFailed" and "repair" in body["error"]
    assert body["violations"] == [{"check": "status_wording", "kind": "forbidden_term", "find": "It was verified.", "message": "m"}] and "script" not in body
    assert fake.other.get("podcast_jobs", {}) == {}


def test_a_dry_run_refuses_what_a_generation_refuses_and_needs_the_admin_key(gen_env):
    fake, canned, service = gen_env
    assert dry_run("nope").status_code == 404
    assert dry_run(new_list()).status_code == 409                               # a draft list
    lid = approved_list(fake, canned)
    fake.store[lid]["items"][0]["title"] = "edited after approval"
    assert dry_run(lid).status_code == 409
    assert client.post("/api/admin/curated/dry-run", json={"list_id": lid}).status_code == 401


def test_a_generation_passes_the_producers_title_to_the_service(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    assert generate(lid, title="722 papers overnight: OpenAI's mathematics release").status_code == 200
    assert generate(lid).status_code == 200
    assert service.titles == ["722 papers overnight: OpenAI's mathematics release", None]


def test_a_dry_run_failure_returns_the_full_diagnostics_and_a_success_returns_the_model_calls(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    diag = {"model_calls": {"notes": 8, "section_writer": 14, "checks": 6, "metadata": 0}, "model_calls_total": 28, "trace": [{"stage": "write", "full_attempt": 1}],
            "section_words": {"opening": {"words": 100, "budget": 108, "lo": 92, "hi": 124}}, "checks": [{"attempt": 1, "curated_checks": {}}],
            "plan": [{"key": "opening", "budget": 108}], "rejection_count": 3}

    async def failing(*a, **k):
        e = curated_script.ScriptRepairFailed([{"check": "section_length", "kind": "section_too_long", "find": None, "message": "m"}])
        e.diagnostics = diag
        raise e
    with patch.object(curated_pipeline, "generate_curated_content", failing), patch("utils.api_keys.get_google_api_key", return_value="k"), \
         patch.object(curated_mode.CuratedRun, "confirmed_papers", lambda self: []):
        body = dry_run(lid).json()
    assert body["status"] == "failed" and body["model_calls_total"] == 28 and body["model_calls"]["section_writer"] == 14
    assert body["trace"] == diag["trace"] and body["section_words"]["opening"]["budget"] == 108 and body["checks"] == diag["checks"] and body["rejection_count"] == 3
    ok = stub_generation()
    with patch.object(curated_pipeline, "generate_curated_content", ok), patch("utils.api_keys.get_google_api_key", return_value="k"), \
         patch.object(curated_mode.CuratedRun, "confirmed_papers", lambda self: []):
        body = dry_run(lid).json()
    assert body["status"] == "ok" and body["model_calls"] == {} and body["model_calls_total"] == 0


# --- the supplied-script check -------------------------------------------------------------------------------------------------------------------------
def stub_check(passed=True, violations=None, words=1100):
    async def fake(request, context, check_llm, script, title="", job_id="", with_metadata=False, sleep=None):
        fake.args = {"script": script, "title": title, "duration": request.duration, "with_metadata": with_metadata, "title_on_run": context.curated.title}
        return curated_pipeline.SuppliedCheck(passed=passed, words=words, min_words=960, max_words=1200, format_problems=[], violations=violations or [],
                                              entry={"attempt": 1, "passed": passed}, model_calls={"checks": 3, "metadata": 0})
    fake.args = None
    return fake


def check_script(lid, **body):
    return client.post("/api/admin/curated/check-script", json={"list_id": lid, "script": "HOST: Hello there.\nEXPERT: Hi.", "title": "A title", **body}, headers=KEY)


def patched(stub):
    return patch.object(curated_pipeline, "check_supplied_script", stub), patch("utils.api_keys.get_google_api_key", return_value="k"),         patch.object(curated_mode.CuratedRun, "confirmed_papers", lambda self: [])


def test_a_passing_script_with_generate_false_returns_the_results_and_writes_nothing(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    before = repr(fake.store)
    stub = stub_check()
    a, b, c = patched(stub)
    with a, b, c:
        r = check_script(lid, duration="8-10 minutes")
    body = r.json()
    assert r.status_code == 200 and body["status"] == "pass" and body["passed"] is True and body["words"] == 1100 and body["generated"] is False
    assert body["written"] == "nothing" and body["published"] is False and body["limits"] == {"min_words": 960, "max_words": 1200} and body["check_results"]
    assert stub.args["with_metadata"] is False and stub.args["duration"] == "8-10 minutes" and stub.args["title_on_run"] == "A title"
    assert repr(fake.store) == before and fake.other.get("podcast_jobs", {}) == {} and service.calls == []       # no job, no list change, no audio


def test_a_failing_script_returns_the_violations_and_is_never_generated_even_with_generate_true(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    viol = [{"check": "status_wording", "kind": "forbidden_term", "find": "It was verified.", "message": "m", "raw": {"x": 1}}]
    a, b, c = patched(stub_check(passed=False, violations=viol))
    with a, b, c:
        r = check_script(lid, generate=True)
    body = r.json()
    assert r.status_code == 200 and body["status"] == "fail" and body["generated"] is False and "job_id" not in body and body["generate_skipped"]
    assert body["violations"] == [{"check": "status_wording", "kind": "forbidden_term", "find": "It was verified.", "message": "m"}]
    assert fake.other.get("podcast_jobs", {}) == {} and service.calls == [] and "jobs" not in fake.store[lid]


def test_generate_true_with_every_check_passed_makes_one_private_job_from_the_supplied_script(gen_env):
    fake, canned, service = gen_env
    lid = approved_list(fake, canned)
    a, b, c = patched(stub_check())
    with a, b, c:
        r = check_script(lid, generate=True, expertise_level="general")
    body = r.json()
    assert r.status_code == 200 and body["generated"] is True and body["published"] is False and body["job_status"] == "completed"
    job = fake.other["podcast_jobs"][body["job_id"]]
    assert job["submitted_to_rss"] is False and job["supplied_script"] is True and job["mode"] == "curated_sources" and fake.store[lid]["jobs"] == [body["job_id"]]
    assert service.supplied[-1] == {"script": "HOST: Hello there.\nEXPERT: Hi.", "title": "A title"} and service.titles[-1] == "A title"


def test_the_check_script_route_refuses_what_a_generation_refuses_and_needs_the_admin_key(gen_env):
    fake, canned, service = gen_env
    assert check_script("nope").status_code == 404
    assert check_script(new_list()).status_code == 409
    lid = approved_list(fake, canned)
    assert client.post("/api/admin/curated/check-script", json={"list_id": lid, "script": "HOST: x", "title": "t"}).status_code == 401
    fake.store[lid]["items"][0]["title"] = "edited after approval"
    assert check_script(lid).status_code == 409


# --- a company release at a web address ----------------------------------------------------------------------------------------------------
REL = {"url": "https://www.anthropic.com/research/eth.pdf", "title": "The Exponential Time Hypothesis Revisited", "company": "Anthropic", "date": "2026-10-31"}


def web_item():
    ids = {"release_url": REL["url"]}
    return {"item_id": cs.item_id(ids), "input": REL["url"], "class": cs.COMPANY_RELEASE, "added_by": "gary", "identifiers": ids, "title": REL["title"],
            "authors": ["Anthropic"], "year": 2026, "venue": None, "url": REL["url"], "evidence_text": "text", "company": "Anthropic", "date": REL["date"],
            "confirmation": {"status": cs.CONFIRMED, "registry": "web_release", "url": REL["url"], "sha256": "ab" * 32, "fetched_at": "2026-11-03T00:00:00Z"},
            "result_status": "unverified", "relevance_score": None, "approved": True}


def post_release(lid, answer):
    async def fake(url, title, company, date, authors=(), fetch=None, pdf_reader=None):
        assert (url, title, company, date) == (REL["url"], REL["title"], REL["company"], REL["date"])
        if isinstance(answer, Exception):
            raise answer
        return answer
    with patch.object(cwr, "confirm_web_release", fake):
        return client.post(f"/api/admin/curated/lists/{lid}/company-releases", json=REL, headers=KEY)


def test_a_web_release_is_added_with_its_pin_and_shown_in_the_answer(env):
    fake, _ = env
    lid = new_list()
    r = post_release(lid, web_item())
    body = r.json()
    assert r.status_code == 200 and len(body["added"]) == 1 and body["refused"] == []
    assert body["added"][0]["sha256"] == "ab" * 32 and body["added"][0]["fetched_at"] == "2026-11-03T00:00:00Z" and body["added"][0]["class"] == cs.COMPANY_RELEASE
    assert fake.store[lid]["items"][0]["confirmation"]["sha256"] == "ab" * 32


def test_a_refused_web_release_is_reported_with_its_reason_and_not_stored(env):
    fake, _ = env
    lid = new_list()
    refusal = cwr._refused(REL["url"], "title_not_in_document", "the title you gave does not occur in the fetched document")
    r = post_release(lid, refusal)
    assert r.status_code == 200 and r.json()["added"] == [] and r.json()["refused"][0]["reason"] == "title_not_in_document"
    assert fake.store[lid]["items"] == [] and fake.store[lid]["refused"][0]["reason"] == "title_not_in_document"


def test_a_web_release_that_cannot_be_reached_adds_nothing_and_is_503(env):
    fake, _ = env
    lid = new_list()
    r = post_release(lid, cwr.WebReleaseUnavailable("the address could not be read (TimeoutError)"))
    assert r.status_code == 503 and fake.store[lid]["items"] == []


def test_the_same_web_release_twice_is_a_duplicate(env):
    fake, _ = env
    lid = new_list()
    post_release(lid, web_item())
    r = post_release(lid, web_item())
    assert r.json()["added"] == [] and r.json()["refused"][0]["reason"] == "duplicate" and len(fake.store[lid]["items"]) == 1


def test_a_web_release_cannot_be_added_to_a_frozen_or_missing_list(env):
    fake, canned = env
    lid = ready_list(canned)
    client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY)
    assert post_release(lid, web_item()).status_code == 409
    assert post_release("nope", web_item()).status_code == 404


def test_the_request_is_bounded(env):
    lid = new_list()
    for bad in ({**REL, "url": "x"}, {**REL, "title": ""}, {**REL, "company": "x" * 61}, {**REL, "authors": ["a"] * 6}, {k: v for k, v in REL.items() if k != "date"}):
        assert client.post(f"/api/admin/curated/lists/{lid}/company-releases", json=bad, headers=KEY).status_code == 422


# --- a journal article evidenced by a transcribed passage, and a chapter's passage reaching the run ---------------------------------------
from tests.unit.test_curated_passage import PASSAGE, Registries as PassageRegistries  # noqa: E402
from tests.unit.test_curated_supplied_abstract import DOI as PASSAGE_DOI, no_abstract  # noqa: E402
from tests.unit.test_curated_chapter import EXCERPT as CHAPTER_EXCERPT, TITLE as CHAPTER_TITLE  # noqa: E402

_real_confirm_with_passage = cs.confirm_with_passage


@pytest.fixture
def passage_env(gen_env):
    fake, canned, service = gen_env

    async def offline(doi, passage, source_note="", http_get=None):
        return await _real_confirm_with_passage(doi, passage, source_note, http_get=PassageRegistries(crossref_by_doi={PASSAGE_DOI: no_abstract()}))
    with patch.object(cs, "confirm_with_passage", offline):
        yield fake, canned, service


def post_passage(lid, **kw):
    body = {"doi": PASSAGE_DOI, "passage": PASSAGE, "source_note": "pp. 367-375", **kw}
    return client.post(f"/api/admin/curated/lists/{lid}/items-with-passage", json=body, headers=KEY)


def post_chapter(lid):
    body = {"identifier": "hdl:11299/185659", "title": CHAPTER_TITLE, "excerpt": CHAPTER_EXCERPT, "book_title": "A Book",
            "authors": "Joseph W. Dauben", "year": "1988", "source_note": "pp. 177-200"}
    return client.post(f"/api/admin/curated/lists/{lid}/chapter", json=body, headers=KEY)


def test_a_passage_goes_to_the_private_store_and_never_into_the_list(passage_env):
    fake, canned, service = passage_env
    lid = new_list()
    r = post_passage(lid)
    assert r.status_code == 200, r.text
    added = r.json()["added"][0]
    assert added["class"] == cs.PEER_REVIEWED and added["passage_chars"] == len(PASSAGE)
    assert PASSAGE[:60] not in repr(fake.store[lid]) and PASSAGE[:60] not in r.text
    stored = fake.other[PRIVATE_COLLECTION][f"{lid}__{added['item_id']}"]
    assert stored["text"] == PASSAGE and stored["text_sha256"] == added["passage_sha256"]
    assert PASSAGE[:60] not in client.get(f"/api/admin/curated/lists/{lid}", headers=KEY).text


def test_a_duplicate_passage_is_refused_and_leaves_the_first_passage_in_place(passage_env):
    fake, canned, service = passage_env
    lid = new_list()
    iid = post_passage(lid).json()["added"][0]["item_id"]
    r = post_passage(lid, passage=PASSAGE + " A different transcription.")
    assert r.json()["added"] == [] and r.json()["refused"][0]["reason"] == "duplicate"
    assert fake.other[PRIVATE_COLLECTION][f"{lid}__{iid}"]["text"] == PASSAGE


def test_a_refused_passage_stores_nothing_and_a_frozen_list_takes_none(passage_env):
    fake, canned, service = passage_env
    lid = new_list()
    r = post_passage(lid, passage=PASSAGE.replace("On the Complexity of k-SAT.", "Elsewhere."))
    assert r.json()["added"] == [] and r.json()["refused"][0]["reason"] == "title_not_in_passage"
    assert fake.store[lid]["items"] == [] and not fake.other.get(PRIVATE_COLLECTION)
    lid2 = ready_list(canned)
    client.post(f"/api/admin/curated/lists/{lid2}/approve", headers=KEY)
    assert post_passage(lid2).status_code == 409


def test_generation_loads_a_journal_passage_and_a_chapter_passage_for_the_run(passage_env):
    """The chapter route stored its passage, but no route loaded it, so a list with a chapter could never be run."""
    fake, canned, service = passage_env
    lid = ready_list(canned)
    pid = post_passage(lid).json()["added"][0]["item_id"]
    r = post_chapter(lid)
    assert r.status_code == 200, r.text
    cid = r.json()["added"]["item_id"]
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    r = generate(lid, topic="Revolutions in mathematics")
    assert r.status_code == 200, r.text
    assert service.private_texts == {pid: PASSAGE, cid: CHAPTER_EXCERPT}


def test_a_dry_run_builds_a_run_from_a_list_with_a_chapter(passage_env):
    fake, canned, service = passage_env
    lid = ready_list(canned)
    assert post_chapter(lid).status_code == 200
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    seen = {}
    real = curated_mode.CuratedRun.from_list_doc.__func__

    def spy(cls, doc, **kw):
        run_ = real(cls, doc, **kw)
        # the rebuild that failed for a chapter confirmed by its passage (the list's other items here are bare fakes, so only the chapter)
        seen["papers"] = [curated_mode.confirmed_from_item(i, run_.pids[i["item_id"]]) for i in run_.items if i["class"] == cs.SCHOLARLY_CHAPTER]
        raise curated_mode.CuratedListError("stop here: the run was built")
    with patch.object(curated_mode.CuratedRun, "from_list_doc", classmethod(spy)):
        r = dry_run(lid, topic="Revolutions in mathematics")
    assert r.status_code == 409 and "the run was built" in r.json()["detail"]
    assert any(p.source_class == cs.SCHOLARLY_CHAPTER and p.abstract == CHAPTER_EXCERPT for p in seen["papers"]), seen["papers"]


def test_a_chapter_added_by_its_passage_counts_toward_the_minimum_and_the_hash(passage_env):
    """It was stored unapproved, and nothing approves an item later, so it was silently left out of every run, the hash and the count."""
    fake, canned, service = passage_env
    lid = new_list()
    add(lid, canned, {"a": [item(cs.PREPRINT, 1), item(cs.PEER_REVIEWED, 2)]})
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 422       # two sources: below the minimum
    assert post_chapter(lid).status_code == 200
    r = client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY)
    assert r.status_code == 200 and r.json()["counts"][cs.SCHOLARLY_CHAPTER] == 1


# --- a passage attached to an item that already has its abstract (a preprint such as Aberdein 2018) ----------------------------------------
ABERDEIN_ABSTRACT = ("In their account of theory change in logic, Aberdein and Read distinguish 'glorious' from 'inglorious' revolutions. "
                     "This paper seeks to resolve a disagreement through consideration of some putative mathematical revolutions.")
ABERDEIN_PASSAGE = ("REDEFINING REVOLUTIONS\n\nANDREW ABERDEIN\n\n[...]\n\n3. Mathematical Revolutions?\n\nThe discussion of mathematical "
                    "revolutions essentially begins with Michael Crowe, who boldly asserts as a ‘law’ that ‘Revolutions never occur "
                    "in mathematics’. Dauben likens mathematical revolutions to the Glorious Revolution of 1688, in the persistence of the "
                    "‘old order’.")


def preprint_with_abstract():
    return item(cs.PREPRINT, 7, title="Redefining Revolutions", evidence_text=ABERDEIN_ABSTRACT,
                identifiers={"arxiv": "1810.07038", "arxiv_version": "v1"})


def list_with_preprint(canned):
    lid = new_list()
    pre = preprint_with_abstract()
    pre["item_id"] = cs.item_id(pre["identifiers"])
    add(lid, canned, {"a": [item(cs.PEER_REVIEWED, 1), item(cs.PEER_REVIEWED, 2), item(cs.COMPANY_RELEASE, 3), pre]})
    return lid, pre["item_id"]


def attach_passage(lid, iid, passage=ABERDEIN_PASSAGE, note="arXiv:1810.07038v1, pp. 1, 4-8"):
    return client.post(f"/api/admin/curated/lists/{lid}/items/{iid}/passage", json={"passage": passage, "source_note": note}, headers=KEY)


def test_a_preprint_with_an_abstract_carries_a_private_passage_and_stays_a_preprint(env):
    fake, canned = env
    lid, iid = list_with_preprint(canned)
    before = cs.list_hash(fake.store[lid]["pin"], fake.store[lid]["items"])
    r = attach_passage(lid, iid)
    assert r.status_code == 200, r.text
    assert r.json()["class"] == cs.PREPRINT and r.json()["passage_chars"] == len(ABERDEIN_PASSAGE)
    stored = next(i for i in fake.store[lid]["items"] if i["item_id"] == iid)
    assert stored["class"] == cs.PREPRINT and stored["evidence_text"] == ABERDEIN_ABSTRACT        # class and abstract unchanged
    assert stored["passage"]["with_abstract"] is True and stored["limits"][-1]["label"] == "passage transcribed by the producer"
    assert "boldly asserts" not in repr(fake.store[lid]) and "boldly asserts" not in r.text
    assert "boldly asserts" not in client.get(f"/api/admin/curated/lists/{lid}", headers=KEY).text
    assert fake.other[PRIVATE_COLLECTION][f"{lid}__{iid}"]["text"] == ABERDEIN_PASSAGE
    assert cs.list_hash(fake.store[lid]["pin"], fake.store[lid]["items"]) != before                 # the passage is in the hash


def test_an_attached_passage_must_contain_the_title_and_a_second_one_is_refused(env):
    fake, canned = env
    lid, iid = list_with_preprint(canned)
    r = attach_passage(lid, iid, passage=ABERDEIN_PASSAGE.replace("REDEFINING REVOLUTIONS", "SOMETHING ELSE"))
    assert r.status_code == 422 and "title_not_in_passage" in r.json()["detail"] and not fake.other.get(PRIVATE_COLLECTION)
    assert attach_passage(lid, iid).status_code == 200
    r = attach_passage(lid, iid, passage=ABERDEIN_PASSAGE + " A different transcription.")
    assert r.status_code == 409 and fake.other[PRIVATE_COLLECTION][f"{lid}__{iid}"]["text"] == ABERDEIN_PASSAGE


def test_a_passage_attaches_only_to_a_confirmed_article_or_preprint_with_an_abstract_on_a_draft(env):
    fake, canned = env
    lid, iid = list_with_preprint(canned)
    rel = next(i["item_id"] for i in fake.store[lid]["items"] if i["class"] == cs.COMPANY_RELEASE)
    assert attach_passage(lid, rel).status_code == 422
    bare = item(cs.PEER_REVIEWED, 9, evidence_text="", title="Redefining Revolutions")
    add(lid, canned, {"b": [bare]})
    r = attach_passage(lid, bare["item_id"])
    assert r.status_code == 422 and "item_has_no_abstract" in r.json()["detail"]
    assert attach_passage(lid, "nope").status_code == 404
    client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY)
    assert attach_passage(lid, iid).status_code == 409 and not fake.other.get(PRIVATE_COLLECTION)


def test_generation_loads_the_attached_passage_after_the_abstract(gen_env):
    fake, canned, service = gen_env
    lid, iid = list_with_preprint(canned)
    assert attach_passage(lid, iid).status_code == 200
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    seen = {}
    real = curated_mode.CuratedRun.from_list_doc.__func__

    def spy(cls, doc, **kw):
        run_ = real(cls, doc, **kw)
        seen["item"] = next(i for i in run_.items if i["item_id"] == iid)
        return run_
    with patch.object(curated_mode.CuratedRun, "from_list_doc", classmethod(spy)):
        r = generate(lid, topic="Revolutions in mathematics")
    assert r.status_code == 200, r.text
    assert service.private_texts == {iid: ABERDEIN_PASSAGE}
    got = seen["item"]
    assert got["class"] == cs.PREPRINT and got["evidence_text"] == ABERDEIN_ABSTRACT + "\n\n" + ABERDEIN_PASSAGE
    assert got["confirmation"]["abstract"] == got["evidence_text"]


def test_a_run_refuses_a_missing_or_unapproved_attached_passage(gen_env):
    fake, canned, service = gen_env
    lid, iid = list_with_preprint(canned)
    attach_passage(lid, iid)
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    key = f"{lid}__{iid}"
    fake.other[PRIVATE_COLLECTION][key]["text"] = ABERDEIN_PASSAGE.replace("1688", "1689")      # not the passage the list was approved with
    r = generate(lid)
    assert r.status_code == 409 and "not the passage the list was approved with" in r.json()["detail"] and service.calls == []
    del fake.other[PRIVATE_COLLECTION][key]
    r = dry_run(lid)
    assert r.status_code == 409 and "missing from the private store" in r.json()["detail"]


def test_clearing_an_attached_passage_restores_the_item_and_removes_the_text(passage_env):
    fake, canned, service = passage_env
    lid, iid = list_with_preprint(canned)
    before = cs.list_hash(fake.store[lid]["pin"], fake.store[lid]["items"])
    attach_passage(lid, iid)
    r = client.delete(f"/api/admin/curated/lists/{lid}/items/{iid}/passage", headers=KEY)
    assert r.status_code == 200 and f"{lid}__{iid}" not in fake.other[PRIVATE_COLLECTION]
    stored = next(i for i in fake.store[lid]["items"] if i["item_id"] == iid)
    assert "passage" not in stored and not [l for l in stored.get("limits") or [] if l["type"] == "passage_supplied"]
    assert cs.list_hash(fake.store[lid]["pin"], fake.store[lid]["items"]) == before
    assert client.delete(f"/api/admin/curated/lists/{lid}/items/{iid}/passage", headers=KEY).status_code == 404
    pid = post_passage(lid).json()["added"][0]["item_id"]                  # evidenced by its passage alone: strike it instead
    assert client.delete(f"/api/admin/curated/lists/{lid}/items/{pid}/passage", headers=KEY).status_code == 409


def test_through_the_dry_run_route_the_writer_is_given_each_passage_whole(gen_env):
    """The first revolutions dry run was written from each passage's first 700 characters; the writer's facts now carry all of it."""
    import curated_script
    fake, canned, service = gen_env
    lid, iid = list_with_preprint(canned)
    long_passage = ABERDEIN_PASSAGE + " " + "Further argument follows here. " * 40 + "THE LAST SENTENCE OF THE PASSAGE."
    assert attach_passage(lid, iid, passage=long_passage).status_code == 200
    assert client.post(f"/api/admin/curated/lists/{lid}/approve", headers=KEY).status_code == 200
    seen = {}
    real = curated_mode.CuratedRun.from_list_doc.__func__

    def spy(cls, doc, **kw):
        run_ = real(cls, doc, **kw)
        seen["facts"] = curated_script.facts_block(run_)
        raise curated_mode.CuratedListError("stop here: the run was built")
    with patch.object(curated_mode.CuratedRun, "from_list_doc", classmethod(spy)):
        dry_run(lid, topic="Revolutions in mathematics")
    assert "THE LAST SENTENCE OF THE PASSAGE" in seen["facts"] and curated_script.PASSAGE_OPEN in seen["facts"]
