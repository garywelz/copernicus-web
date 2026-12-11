"""Every parser of a Gemini reply's structured output is strict (#274, Codex review 6301014915).

For each parser changed: malformed JSON, a truncated object and a missing required field must each raise, with an error naming the caller.
Nothing is repaired, cut out of prose, closed or filled in. (json_reply.parse_json_reply itself is tested in test_json_reply.py; the two paper
analysis parsers in test_neutral_inputs.py; connections in test_json_reply.py.)
"""
import ast
import asyncio
import json
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.modules.setdefault("psutil", MagicMock())          # the service imports psutil, which is not installed everywhere

from json_reply import StructuredReplyError  # noqa: E402

BACKEND = Path(__file__).resolve().parents[2]
EPISODE = {"title": "T", "script": "HOST: Hello.", "description": "D", "keywords": ["k"]}


def _run(coro):
    """Run a coroutine on a private loop (asyncio.run would clear the current loop, which later tests read)."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def _main_functions():
    """main.py's parsers, loaded from its source without importing main (which starts clients at import)."""
    tree = ast.parse((BACKEND / "main.py").read_text(encoding="utf-8"))
    keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in ("_extract_json_from_response", "parse_preprocessing"))
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "PREPROCESS_FIELDS" for t in n.targets))]
    assert len(keep) == 3
    ns = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "main.py", "exec"), ns)
    return ns


def _without(d, key):
    return json.dumps({k: v for k, v in d.items() if k != key})


def _truncated(d):
    return json.dumps(d)[:-12]


MALFORMED = '{"title": "T", "script": "HOST: Hello.",}'            # a trailing comma: was "repaired" before


def _episode_parsers():
    import gemini_generate as gg
    from services import podcast_generation_service as svc
    main = _main_functions()
    return [("gemini_generate.decode_episode", lambda t: gg.decode_episode(t, "gemini_generate", keywords=True), gg.ModelReplyError),
            ("service._extract_json_from_response", lambda t: svc._extract_json_from_response(t, "service.paper_podcast"), gg.ModelReplyError),
            ("main._extract_json_from_response", lambda t: main["_extract_json_from_response"](t, "main.paper_podcast"), gg.ModelReplyError)]


@pytest.mark.parametrize("which", [0, 1, 2])
def test_the_episode_parsers_accept_a_complete_episode(which):
    name, parse, _ = _episode_parsers()[which]
    assert parse(json.dumps(EPISODE))["script"] == "HOST: Hello."
    assert parse(chr(96) * 3 + "json\n" + json.dumps(EPISODE) + "\n" + chr(96) * 3)["title"] == "T"      # one code fence is allowed


@pytest.mark.parametrize("which", [0, 1, 2])
@pytest.mark.parametrize("bad, why", [
    (MALFORMED, "not valid JSON"),
    (_truncated(EPISODE), "not valid JSON"),
    (_without(EPISODE, "description"), "lacks the field 'description'"),
    ('Here it is: ' + json.dumps(EPISODE), "not valid JSON"),                     # prose around it: no longer cut out
    ('{"title": "T", "script": "HOST: Hello."} trailing', "not valid JSON"),
    (json.dumps(dict(EPISODE, script="")), "the field 'script' is empty"),
    (json.dumps(dict(EPISODE, title=7)), "the field 'title' is a number"),
])
def test_the_episode_parsers_raise_naming_the_caller(which, bad, why):
    """Codex review 6301014915: the legacy parser returned {title, script} from malformed JSON, or a repaired four-field object."""
    name, parse, error = _episode_parsers()[which]
    with pytest.raises(error) as e:
        parse(bad)
    caller = {"gemini_generate.decode_episode": "gemini_generate", "service._extract_json_from_response": "service.paper_podcast",
              "main._extract_json_from_response": "main.paper_podcast"}[name]
    assert str(e.value).startswith(caller + ": ") and why in str(e.value)


def test_the_live_generation_branches_require_every_field_and_keywords():
    import inspect
    import gemini_generate as gg
    from services import podcast_generation_service as svc
    src = inspect.getsource(svc.PodcastGenerationService.generate_content_from_research_context)
    assert 'decode_episode(response_text, "service.vertex_generate", keywords=True)' in src
    with pytest.raises(gg.ModelReplyError, match="lacks the field 'keywords'"):
        gg.check_fields({k: v for k, v in EPISODE.items() if k != "keywords"})
    with pytest.raises(gg.ModelReplyError, match="every keyword must be a string"):
        gg.check_fields(dict(EPISODE, keywords=[1]))


def test_the_old_salvage_code_is_gone():
    for path in ("main.py", "services/podcast_generation_service.py", "gemini_generate.py", "json_reply.py", "named_work_check.py",
                 "hostile_referee.py", "paper_processor.py", "enhanced_research_service.py"):
        src = (BACKEND / path).read_text(encoding="utf-8")
        for spelling in ("_extract_essential_json", "clean_json_string", "parsing_attempts", "raw_decode", "_BACKSLASH",
                         "Analysis generated but not in expected JSON format", "_get_default_value", ".setdefault(\"significance\""):
            assert spelling not in src, (path, spelling)
    assert not (BACKEND / "utils" / "json_extraction.py").exists()


def test_main_preprocessing_is_strict():
    parse = _main_functions()["parse_preprocessing"]
    good = {"key_findings": ["f"], "summary": "S", "entities": {"genes": []}}
    assert parse(json.dumps(good)) == good
    for bad, why in (('{"key_findings": ["f"], "summary": "S", "entities": {', "not valid JSON"), (_truncated(good), "not valid JSON"),
                     (_without(good, "entities"), "lacks the field 'entities'"),
                     ('Result: ' + json.dumps(good), "not valid JSON")):
        with pytest.raises(StructuredReplyError) as e:
            parse(bad)
        assert str(e.value).startswith("main.preprocess: ") and why in str(e.value)


# ------------------------------------------------------------------------------------------------ the checks and the curated writer
def _cases(good, field):
    return [('{"x": [1, 2,,]}', "not valid JSON"), (_truncated(good), "not valid JSON"), (_without(good, field), f"lacks the field '{field}'")]


def test_the_referee_parse_is_strict():
    import hostile_referee as hr
    good = {"objections": []}
    assert hr.parse(json.dumps(good), "HOST: hi") == ([], 0)
    for bad, why in _cases({"objections": [{"sentence": "a long enough sentence", "kinds": ["x"]}]}, "objections") + [
            ('Objections: {"objections": []}', "not valid JSON")]:
        with pytest.raises(StructuredReplyError) as e:
            hr.parse(bad, "HOST: hi")
        assert str(e.value).startswith("referee: ") and why in str(e.value)


def test_the_naming_parse_is_strict():
    import named_work_check as nw
    assert nw._parse('{"mentions": []}') == {"mentions": []}
    for bad, why in _cases({"mentions": [{"quote": "Zorblatt (2019)"}]}, "mentions"):
        with pytest.raises(nw.NamingCheckUnavailable) as e:
            nw._parse(bad)
        assert "named-work extraction: " in str(e.value) and why in str(e.value)


@pytest.mark.parametrize("module, fn, field, caller", [("attribution_check", "parse_attributions", "attributions", "attribution check"),
                                                       ("curated_attribution", "parse_verdicts", "verdicts", "curated attribution check")])
def test_the_attribution_parses_are_strict(module, fn, field, caller):
    import importlib
    mod = importlib.import_module(module)
    parse = getattr(mod, fn)
    assert parse(json.dumps({field: []})) == []
    for bad, why in _cases({field: [{"n": 1, "verdict": "supported"}]}, field):
        with pytest.raises(mod.AttributionCheckUnavailable) as e:
            parse(bad)
        assert f"{caller}: " in str(e.value) and why in str(e.value) and e.value.raw == bad[:len(e.value.raw)]


def test_the_curated_writer_parses_are_strict():
    import curated_script as csr
    assert csr.parse_notes_reply('{"notes": [{"claim": "A claim."}]}') == ["A claim."]
    for bad, why in _cases({"notes": [{"claim": "A claim."}]}, "notes") + [('{"notes": ["a bare string"]}', "every note")]:
        with pytest.raises(csr.ScriptPipelineError) as e:
            csr.parse_notes_reply(bad)
        assert why in str(e.value)
    for bad, why in _cases({"dialogue": "HOST: Hello there."}, "dialogue") + [('{"dialogue": 3}', "is a number")]:
        with pytest.raises(csr.SectionFormatError) as e:
            csr.parse_dialogue(bad)
        assert "section writer: " in str(e.value) and why in str(e.value)
    meta = {"title": "T", "description": "D", "keywords": ["k"]}
    assert csr.parse_metadata(json.dumps(meta)) == ("T", "D", ["k"])
    for bad, why in _cases(meta, "keywords") + [(_without(meta, "description"), "lacks the field 'description'"),
                                                 (json.dumps(dict(meta, keywords=[2])), "every keyword")]:
        with pytest.raises(StructuredReplyError) as e:
            csr.parse_metadata(bad)
        assert str(e.value).startswith("metadata: ") and why in str(e.value)


def test_a_malformed_metadata_reply_is_a_failed_attempt_not_partial_metadata():
    import curated_script as csr
    replies = iter(['{"title": "T", "description": "D"}'] * 5)          # keywords missing every time

    async def llm(system, user):
        return next(replies)
    meta, trace = _run(csr.write_metadata(llm, "HOST: hi", "", lambda t, d: [], fallback_description="CODE-BUILT", max_repairs=0))
    # the model's "D" (from an object without keywords) is not used; the documented code-built description is, and the trace says so
    assert trace[0]["problems"] == 1 and trace[-1].get("fallback_description") is True and meta.get("description") == "CODE-BUILT"


# ------------------------------------------------------------------------------------------------ research, knowledge map
def test_the_theme_parse_is_strict():
    import enhanced_research_service as ers
    theme = {"theme": "T", "expansion_directives": "E", "technical_depth": "low", "estimated_duration": 90,
             "speaker_assignments": ["host"], "key_concepts": ["c"]}
    svc = ers.EnhancedResearchService("k")

    def themes(reply):
        async def fake(prompt, max_tokens=0):
            return reply
        svc._call_google_ai = fake
        return _run(svc._extract_themes_from_research([], "topic"))
    assert themes(json.dumps({"themes": [theme]}))[0].estimated_duration == 90
    for bad, why in _cases({"themes": [theme]}, "themes") + [(json.dumps({"themes": [_without_d(theme, "key_concepts")]}),
                                                              "research.themes[1]: the reply lacks the field 'key_concepts'"),
                                                             (json.dumps({"themes": []}), "no themes")]:
        with pytest.raises(Exception) as e:
            themes(bad)
        assert why in str(e.value)


def _without_d(d, key):
    return {k: v for k, v in d.items() if k != key}


def test_the_knowledge_map_parse_is_strict():
    from services.knowledge_map_service import parse_concepts
    assert parse_concepts(chr(96) * 3 + 'json\n["groups", "rings"]\n' + chr(96) * 3) == ["groups", "rings"]
    for bad, why in (('["groups", "rings",]', "not valid JSON"), ('["groups", "ri', "not valid JSON"),
                     ('{"concepts": ["groups"]}', "is a JSON object, not a JSON array"), ('["groups", 3]', "every concept"),
                     ('Concepts: ["groups"]', "not valid JSON")):
        with pytest.raises(StructuredReplyError) as e:
            parse_concepts(bad)
        assert str(e.value).startswith("knowledge_map: ") and why in str(e.value)


# ------------------------------------------------------------------------------------------------ Codex review 6301428832
FENCE = chr(96) * 3


def fenced(obj) -> str:
    return FENCE + "json\n" + json.dumps(obj) + "\n" + FENCE


def _fenced_paths():
    """(name, parse, a valid object, how to read the parse's result back) for every path that decodes a Gemini reply's JSON."""
    import gemini_generate as gg
    import hostile_referee as hr
    import named_work_check as nw
    import attribution_check as ac
    import curated_attribution as ca
    import curated_script as csr
    import search_queries as sq
    from services import podcast_generation_service as svc
    from services.knowledge_map_service import parse_concepts
    main = _main_functions()
    pre = {"key_findings": ["f"], "summary": "S", "entities": {}}
    verdicts = {"verdicts": [{"n": 1, "verdict": "supported", "credited_person": None, "person_words_belong_to_someone_else": False,
                              "reason": ""}]}
    return [
        ("gemini_generate.decode_episode", lambda t: gg.decode_episode(t, "c", keywords=True), EPISODE, lambda r: r),
        ("gemini_generate.parse_reply", lambda t: json.loads(gg.parse_reply(
            {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": t}]}}]})), EPISODE, lambda r: r),
        ("service._extract_json_from_response", lambda t: svc._extract_json_from_response(t, "c"), EPISODE,
         lambda r: dict(r, keywords=EPISODE["keywords"])),
        ("main._extract_json_from_response", lambda t: main["_extract_json_from_response"](t, "c"), EPISODE,
         lambda r: dict(r, keywords=EPISODE["keywords"])),
        ("main.parse_preprocessing", main["parse_preprocessing"], pre, lambda r: r),
        ("hostile_referee.parse", lambda t: hr.parse(t, "HOST: hi"), {"objections": []}, lambda r: {"objections": r[0]}),
        ("named_work_check._parse", nw._parse, {"mentions": []}, lambda r: r),
        ("attribution_check.parse_attributions", ac.parse_attributions, {"attributions": []}, lambda r: {"attributions": r}),
        ("curated_attribution.parse_verdicts", ca.parse_verdicts, verdicts, lambda r: {"verdicts": r}),
        ("curated_script.parse_notes_reply", csr.parse_notes_reply, {"notes": [{"claim": "C."}]},
         lambda r: {"notes": [{"claim": c} for c in r]}),
        ("curated_script.parse_dialogue", csr.parse_dialogue, {"dialogue": "HOST: Hello there."}, lambda r: {"dialogue": r}),
        ("curated_script.parse_metadata", csr.parse_metadata, {"title": "T", "description": "D", "keywords": ["k"]},
         lambda r: {"title": r[0], "description": r[1], "keywords": r[2]}),
        ("knowledge_map.parse_concepts", parse_concepts, ["groups", "rings"], lambda r: r),
        ("search_queries.parse_queries", sq.parse_queries, {"queries": ["all:mathlib AND all:network"]}, lambda r: {"queries": r}),
    ]


@pytest.mark.parametrize("which", range(14))
def test_the_same_fenced_reply_is_accepted_on_every_path_that_decodes(which):
    """Codex review 6301428832, blocker 1: one optional code fence is stripped on every path, and nothing else differs."""
    name, parse, good, back = _fenced_paths()[which]
    assert back(parse(fenced(good))) == back(parse(json.dumps(good))) == good, name


def _service_with(monkeypatch, vertex_reply=None):
    from services import podcast_generation_service as svc
    from tests.unit import test_fix1_service_wiring as wiring
    service = svc.PodcastGenerationService()
    if vertex_reply is None:
        monkeypatch.setenv("DISABLE_VERTEX_AI", "1")
        service.vertex_ai_model = None
    else:
        from types import SimpleNamespace as NS
        monkeypatch.setenv("DISABLE_VERTEX_AI", "0")
        monkeypatch.setenv("COPERNICUS_DISABLE_VERTEX_AI", "0")
        monkeypatch.setattr(svc, "VERTEX_AI_AVAILABLE", True)
        monkeypatch.setattr(svc, "google_genai_client", object())
        response = NS(candidates=[NS(finish_reason="STOP", content=NS(parts=[NS(text=vertex_reply, thought=None)]))],
                      model_version="gemini-3.8-flash", prompt_feedback=None)
        service.vertex_ai_model = NS(models=NS(generate_content=lambda **k: response))
    return service, wiring


@pytest.mark.parametrize("transport", ["developer_api", "vertex"])
def test_one_fenced_stop_reply_is_accepted_end_to_end_on_each_transport(monkeypatch, transport):
    """The production generation call: a fenced STOP reply passes on both transports (the Developer API branch used a second, plain
    json.loads, and rejected it)."""
    import requests
    from models.podcast import PodcastRequest
    if transport == "developer_api":
        payload = {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": fenced(EPISODE)}]}}], "modelVersion": "gemini-3.8-flash"}
        monkeypatch.setattr(requests, "post", lambda *a, **k: type("R", (), {"status_code": 200, "json": lambda self: payload})())
        service, wiring = _service_with(monkeypatch)
    else:
        service, wiring = _service_with(monkeypatch, vertex_reply=fenced(EPISODE))
    out = _run(service.generate_content_from_research_context(PodcastRequest(topic="t"), wiring._ctx(), "k"))
    assert out["title"] == "T" and out["script"].startswith("HOST:") and out["keywords"] == ["k"]


# ---------------------------------------------------------------- the referee (blocker 2)
OBJECTION = {"sentence": "The preprint proves the Riemann Hypothesis for every L-function.", "kind": "claim_beyond_sources",
             "reason": "no source says so", "source": "P1"}


@pytest.mark.parametrize("bad, why", [
    (None, "objection 1: the entry is null"),                                                   # a malformed entry: {"objections": [null]}
    ("a string", "objection 1: the entry is a string"),
    ({k: v for k, v in OBJECTION.items() if k != "reason"}, "objection 1: the entry lacks the field 'reason'"),   # a missing field
    (dict(OBJECTION, source=1), "the field 'source' is a number, not a string"),                # a wrongly typed field
    (dict(OBJECTION, kind="nonsense"), "is not one the prompt offers"),
    (dict(OBJECTION, sentence=""), "the field 'sentence' is empty"),
])
def test_a_malformed_referee_entry_fails_that_judges_read_and_holds(bad, why):
    import hostile_referee as hr
    with pytest.raises(StructuredReplyError) as e:
        hr.parse(json.dumps({"objections": [bad]}), "HOST: hi")
    assert why in str(e.value)

    async def judge(system, user):
        return json.dumps({"objections": [bad]})

    async def clean(system, user):
        return json.dumps({"objections": []})

    async def no_sleep(s):
        return None
    rn = MagicMock()
    import hostile_referee as hr2
    original = hr2.prompt
    try:
        hr2.prompt = lambda run, script: "PROMPT"
        res = _run(hr2.referee(rn, "HOST: hi", calls={"m1": judge, "m2": clean}, retries=1, sleep=no_sleep))
    finally:
        hr2.prompt = original
    assert "m1" in res.errors and why in res.errors["m1"]                 # recorded as a failed read
    assert res.valid_judges == ["m2"] and res.hold                       # never counted as a read, never "no objections"
    assert res.to_dict()["valid"] == ["m2"] and res.to_dict()["hold"] is True


def test_the_referee_holds_without_two_valid_reads_and_a_combined_read_needs_both():
    import hostile_referee as hr
    assert hr.MIN_VALID_READS == 2
    one = hr.RefereeResult(members=["m1"], valid=["m1"])
    assert one.hold                                                       # one judge alone is not enough
    both = hr.RefereeResult(members=["m1", "m2"], valid=["m1", "m2"])
    assert not both.hold
    failed_second = hr.RefereeResult(members=["m1", "m2"], valid=["m1"], errors={"m2": "StructuredReplyError: ..."})
    combined = hr.combine(both, failed_second)
    assert combined.valid_judges == ["m1"] and combined.hold
    old = hr.RefereeResult.from_dict({"members": ["m1", "m2"], "objections": [], "errors": {}})   # a record written before `valid`
    assert old.valid_judges == ["m1", "m2"] and not old.hold
    assert hr.RefereeResult(members=["m1", "m2"], valid=["m1", "m2"], advisory=True, errors={"m1": "x"}).hold is False   # advisory: Gary's rule


# ---------------------------------------------------------------- focused queries (blocker 3)
@pytest.mark.parametrize("bad, why", [
    ('{"queries": ["all:mathlib AND all:network", "not a query"]}', "query 2 is not a valid focused query"),   # one bad element
    ('{"queries": ["all:mathlib AND all:network", 7]}', "query 2 is not a valid focused query"),
    ('{"queries": ["all:mathlib AND all:network", "all:mathlib AND all:network"]}', "query 2 repeats"),
    ('{"queries": []}', "has 0 queries"),
    ('{"queries": ["all:a1 AND all:b1", "all:a2 AND all:b2", "all:a3 AND all:b3", "all:a4 AND all:b4"]}', "has 4 queries"),
    ('{"queries": ["all:mathlib AND all:net', "not valid JSON"),
    ('{"query": []}', "lacks the field 'queries'"),
])
def test_a_partly_invalid_query_list_is_rejected_whole(bad, why):
    import search_queries as sq
    with pytest.raises(StructuredReplyError) as e:
        sq.parse_queries(bad)
    assert str(e.value).startswith("focused queries: ") and why in str(e.value)


def test_the_deterministic_fallback_is_logged_and_traced_when_the_model_reply_fails(caplog):
    import logging
    import search_queries as sq
    topic = "Proof dependency graphs in formal mathematics libraries: the network structure of mathlib and Metamath"

    async def partial(system, user):
        return '{"queries": ["all:mathlib AND all:network", "not a query"]}'
    trace = []
    with caplog.at_level(logging.WARNING, logger="search_queries"):
        got = _run(sq.focused_queries(topic, partial, trace=trace, caller="research.focused_queries"))
    assert got == sq.valid_queries(sq.fallback_queries(topic))            # the deterministic queries, not the model's one valid element
    assert trace == [{"stage": "focused_queries", "caller": "research.focused_queries", "fallback": "deterministic_queries",
                      "reason": "StructuredReplyError: focused queries: query 2 is not a valid focused query"}]
    warn = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert warn and "research.focused_queries" in warn[0].getMessage() and "query 2 is not a valid" in warn[0].getMessage()


def test_without_a_model_the_deterministic_queries_are_the_plan_and_nothing_is_recorded(caplog):
    import logging
    import search_queries as sq
    trace = []
    with caplog.at_level(logging.WARNING, logger="search_queries"):
        got = _run(sq.focused_queries("network structure of mathlib and metamath", None, trace=trace))
    assert got and trace == [] and not [r for r in caplog.records if r.levelno >= logging.WARNING]


def test_a_good_model_reply_is_used_whole():
    import search_queries as sq

    async def good(system, user):
        return fenced({"queries": ["all:mathlib AND all:network", "all:metamath AND all:dependency"]})
    trace = []
    assert _run(sq.focused_queries("t", good, trace=trace)) == ["all:mathlib AND all:network", "all:metamath AND all:dependency"]
    assert trace == []


def test_the_research_fallbacks_reach_the_job_record():
    import inspect
    import research_pipeline as rp
    import podcast_research_integrator as pri
    from services import podcast_generation_service as svc
    assert rp.ComprehensiveResearchPipeline().fallbacks == []
    assert "trace=self.fallbacks" in inspect.getsource(rp.ComprehensiveResearchPipeline._add_focused_arxiv_results)
    src = inspect.getsource(pri.PodcastResearchIntegrator.comprehensive_research_for_podcast)
    assert "self.research_pipeline.fallbacks = []" in src and "fallbacks=list(getattr(self.research_pipeline" in src
    assert "'research_fallbacks': list(getattr(research_context, 'fallbacks'" in inspect.getsource(svc.PodcastGenerationService)


# ---------------------------------------------------------------- step 4: per-entry validation in the checks
@pytest.mark.parametrize("bad, why", [
    (None, "mention 1: the entry is null"),
    ({"quote": "Zorblatt (2019)", "authors": ["Zorblatt"], "title_words": []}, "lacks the field 'year'"),
    ({"quote": "Zorblatt (2019)", "authors": "Zorblatt", "year": 2019, "title_words": []}, "the field 'authors' is a string"),
    ({"quote": "Zorblatt (2019)", "authors": [1], "year": 2019, "title_words": []}, "every item of 'authors'"),
    ({"quote": "", "authors": [], "year": None, "title_words": []}, "the field 'quote' is empty"),
])
def test_one_malformed_mention_fails_the_whole_naming_extraction(bad, why):
    """A skipped mention could hide an unlisted work, so the naming check would pass; now the check is unavailable and the run holds."""
    import named_work_check as nw

    async def reply(system, user):
        return json.dumps({"mentions": [bad]})
    with pytest.raises(nw.NamingCheckUnavailable) as e:
        _run(nw._extract(reply, "SCRIPT", "HOST: hi"))
    assert why in str(e.value)


@pytest.mark.parametrize("bad, why", [
    ({"n": "1", "verdict": "supported", "credited_person": None, "person_words_belong_to_someone_else": False, "reason": ""}, "'n' is a string"),
    ({"n": 1, "verdict": "maybe", "credited_person": None, "person_words_belong_to_someone_else": False, "reason": ""}, "the verdict is not"),
    ({"n": 1, "verdict": "supported", "credited_person": None, "reason": ""}, "lacks the field 'person_words_belong_to_someone_else'"),
    ({"n": 1, "verdict": "supported", "credited_person": None, "person_words_belong_to_someone_else": "no", "reason": ""}, "is a string, not true or false"),
])
def test_one_malformed_curated_verdict_fails_the_whole_answer(bad, why):
    import curated_attribution as ca
    with pytest.raises(ca.AttributionCheckUnavailable) as e:
        ca.parse_verdicts(json.dumps({"verdicts": [bad]}))
    assert why in str(e.value)
    twice = {"n": 1, "verdict": "supported", "credited_person": None, "person_words_belong_to_someone_else": False, "reason": ""}
    with pytest.raises(ca.AttributionCheckUnavailable, match="judged twice"):
        ca.parse_verdicts(json.dumps({"verdicts": [twice, twice]}))


# ---------------------------------------------------------------- duplicate keys (Codex review 6301662212)
def _with_duplicates(good):
    """(top-level duplicate, nested duplicate) versions of a valid reply. json.loads alone would keep the last value of each silently."""
    if isinstance(good, dict):
        first = next(iter(good))
        body = json.dumps(good)
        top = "{" + json.dumps(first) + ": " + json.dumps(good[first]) + ", " + body[1:]
        nested = body[:-1] + ', "extra": {"a": 1, "a": 2}}'
    else:
        top = '{"a": 1, "a": 2}'
        nested = json.dumps(good)[:-1] + ', {"a": 1, "a": 2}]'
    return top, nested


@pytest.mark.parametrize("which", range(14))
@pytest.mark.parametrize("level", ["top", "nested"])
@pytest.mark.parametrize("fence", [False, True])
def test_a_repeated_key_raises_on_every_decoding_path(which, level, fence):
    name, parse, good, _ = _fenced_paths()[which]
    raw = _with_duplicates(good)[0 if level == "top" else 1]
    if fence:
        raw = FENCE + "json\n" + raw + "\n" + FENCE
    with pytest.raises(Exception) as e:
        parse(raw)
    assert "repeats the key" in str(e.value), (name, str(e.value))


def test_the_decoder_names_the_key_and_the_caller():
    with pytest.raises(StructuredReplyError) as e:
        from json_reply import parse_json_reply
        parse_json_reply('{"a": {"b": [{"c": 1, "c": 2}]}}', caller="the caller")
    assert str(e.value) == "the caller: the reply repeats the key 'c' in one object"


def test_objections_given_twice_is_a_failed_read_never_no_objections():
    """Codex review 6301662212: a malformed list overwritten by an empty one read as a clean read with no objections."""
    import hostile_referee as hr
    reply = '{"objections": [null], "objections": []}'
    with pytest.raises(StructuredReplyError, match="repeats the key 'objections'"):
        hr.parse(reply, "HOST: hi")

    async def judge(system, user):
        return reply

    async def clean(system, user):
        return json.dumps({"objections": []})

    async def no_sleep(s):
        return None
    original = hr.prompt
    try:
        hr.prompt = lambda run, script: "PROMPT"
        res = _run(hr.referee(MagicMock(), "HOST: hi", calls={"m1": judge, "m2": clean}, retries=1, sleep=no_sleep))
    finally:
        hr.prompt = original
    assert "repeats the key 'objections'" in res.errors["m1"] and res.valid_judges == ["m2"] and res.hold
