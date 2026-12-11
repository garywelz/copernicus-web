"""json_reply.parse_json_reply is strict (#274, Codex review 6301014915): one optional code fence is removed and nothing else changes.
Malformed, truncated or incomplete structured output raises StructuredReplyError naming the caller; nothing is repaired or salvaged."""
import sys
from unittest.mock import MagicMock

import pytest

try:
    import psutil  # noqa: F401
except ImportError:
    sys.modules["psutil"] = MagicMock()

from json_reply import StructuredReplyError, parse_json_reply

FENCE = chr(96) * 3
BS = chr(92)


def test_plain_json():
    assert parse_json_reply('{"a": 1}') == {"a": 1}


def test_fenced_json_with_and_without_language():
    assert parse_json_reply(FENCE + 'json\n{"a": [1, 2]}\n' + FENCE) == {"a": [1, 2]}
    assert parse_json_reply("  " + FENCE + '\n{"a": 1}\n' + FENCE + "  \n") == {"a": 1}
    assert parse_json_reply(FENCE + 'json\n[["a", "b"], ["c"]]\n' + FENCE) == [["a", "b"], ["c"]]


def test_valid_escapes_and_doubled_latex_backslashes_read_normally():
    assert parse_json_reply('{"a": "line1' + BS + 'nline2 ' + BS + '"q' + BS + '" ' + BS + BS + ' ok"}')["a"] == "line1\nline2 \"q\" " + BS + " ok"
    assert parse_json_reply('{"s": "$' + BS + BS + 'alpha$"}')["s"] == "$" + BS + "alpha$"


@pytest.mark.parametrize("bad", [
    "",                                                              # empty
    "no json here",                                                  # not JSON
    'Here is the analysis:\n{"a": "x"}\nHope this helps.',           # prose around an object: no longer cut out
    'Connections:\n[["x"]]\nDone.',                                  # prose around an array
    FENCE + 'json\n{"a": "cut off mid-str',                          # truncated, fenced
    '{"a": 1',                                                       # truncated object
    "[1, 2",                                                         # truncated array
    '{"a": 1,}',                                                     # trailing comma: no longer removed
    '{"a": "' + BS + 'alpha"}',                                      # a lone LaTeX backslash: no longer re-escaped
    '{"a": "cost is 5 ' + BS + '%"}',                                # a lone backslash before a symbol
    '{"a": 1} {"b": 2}',                                             # two values
])
def test_malformed_or_truncated_output_raises_naming_the_caller(bad):
    with pytest.raises(StructuredReplyError, match="^the caller: "):
        parse_json_reply(bad, caller="the caller")


def test_the_type_and_the_required_fields_are_checked():
    spec = {"title": str, "n": (int, float), "items": list}
    assert parse_json_reply('{"title": "T", "n": 2, "items": []}', caller="c", required=spec)["n"] == 2
    for raw, why in (('["a"]', "is a JSON array, not a JSON object"),
                     ('{"n": 2, "items": []}', "lacks the field 'title'"),
                     ('{"title": "  ", "n": 2, "items": []}', "the field 'title' is empty"),
                     ('{"title": "T", "n": "2", "items": []}', "the field 'n' is a string, not a number"),
                     ('{"title": "T", "n": true, "items": []}', "the field 'n' is true or false"),
                     ('{"title": "T", "n": 2, "items": {}}', "the field 'items' is a JSON object, not a JSON array")):
        with pytest.raises(StructuredReplyError) as e:
            parse_json_reply(raw, caller="c", required=spec)
        assert str(e.value).startswith("c: ") and why in str(e.value)
    with pytest.raises(StructuredReplyError, match="is a JSON object, not a JSON array"):
        parse_json_reply('{"a": 1}', caller="c", expect=list)


def test_the_analysis_callers_use_it_and_thinking_is_off_or_low():
    import inspect
    import enhanced_research_service as ers
    import paper_processor
    assert 'parse_json_reply(response, caller="research.paper_analysis"' in inspect.getsource(ers.EnhancedResearchService._analyze_single_paper)
    assert 'parse_json_reply(response_text, caller="paper_processor"' in inspect.getsource(paper_processor.analyze_paper_with_gemini)
    assert "thinking_budget_2x=0" in inspect.getsource(ers.EnhancedResearchService._call_google_ai)   # off on 2.x, low on 3.x (gemini_model)


def _connections(reply):
    import asyncio
    import enhanced_research_service as ers
    from types import SimpleNamespace as NS
    svc = ers.EnhancedResearchService("k")
    seen = {}

    async def fake(prompt, max_tokens=1000):
        seen["max"] = max_tokens
        return reply
    svc._call_google_ai = fake
    analyses = [NS(title="t%d" % i, summary="s", key_findings=["f"]) for i in range(2)]
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(svc._find_paper_connections(analyses)), seen
    finally:
        loop.close()


def test_connection_analysis_reads_a_fenced_array_and_asks_for_8192_tokens():
    got, seen = _connections(FENCE + 'json\n[["Paper 1 links to Paper 2"], ["Paper 2 links back"]]\n' + FENCE)
    assert got == [["Paper 1 links to Paper 2"], ["Paper 2 links back"]] and seen["max"] == 8192   # 2500 before #274


@pytest.mark.parametrize("bad", ['[["Paper 1 links to Paper 2"], "a bare string"]',     # wrong shape: no longer coerced to ["a bare string"]
                                 '[["Paper 3 performs amplitude',                       # truncated
                                 '{"connections": []}'])                                # wrong type
def test_connection_analysis_does_not_use_a_malformed_reply(bad):
    got, _ = _connections(bad)
    assert got == [[], []]     # the documented degrade: no connections, never the model's malformed text
