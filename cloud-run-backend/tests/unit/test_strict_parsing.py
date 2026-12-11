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
