"""One Gemini model, explicit settings, checked replies, no fallback (gemini_model.py; copernicus-web #274, Codex review 6300684518)."""
import asyncio
import json
import logging
import re
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

import gemini_model as gm

BACKEND = Path(__file__).resolve().parents[2]


def run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def ok_payload(text='{"a": 1}', finish="STOP", version="gemini-3.8-flash"):
    return {"modelVersion": version, "candidates": [{"finishReason": finish, "content": {"parts": [{"text": text}]}}]}


class FakeResponse:
    def __init__(self, payload, status=200):
        self.status_code, self._payload = status, payload

    def json(self):
        return self._payload


def recording_post(payload=None, status=200):
    seen = []

    def post(url, headers, json, timeout):
        seen.append({"url": url, "headers": headers, "body": json})
        return FakeResponse(payload if payload is not None else ok_payload(), status)
    return post, seen


# ---------------------------------------------------------------- the model setting
def test_the_default_is_gemini_3_8_flash_and_the_env_var_overrides_it():
    assert gm.DEFAULT_GEMINI_MODEL == "gemini-3.8-flash" == gm.model_from_env({})
    assert gm.model_from_env({"GEMINI_MODEL": " gemini-9-test "}) == "gemini-9-test"
    assert gm.model_from_env({"GEMINI_MODEL": "  "}) == "gemini-3.8-flash"


def test_thinking_is_explicit_for_both_model_generations():
    assert gm.thinking_config("gemini-2.5-flash", 0) == {"thinkingBudget": 0}
    assert gm.thinking_config("models/gemini-2.5-flash", 4096) == {"thinkingBudget": 4096}
    assert gm.thinking_config("gemini-3.8-flash", 0) == {"thinkingLevel": "low"}


def test_every_rest_request_sets_the_output_limit_and_thinking():
    body = gm.rest_request("P", "gemini-3.8-flash", 1234, system="S", temperature=0, json_mode=True)
    assert body["generationConfig"] == {"maxOutputTokens": 1234, "thinkingConfig": {"thinkingLevel": "low"}, "temperature": 0,
                                        "responseMimeType": "application/json"}
    assert body["systemInstruction"]["parts"][0]["text"] == "S" and body["contents"][0]["parts"][0]["text"] == "P"


def test_every_vertex_config_sets_the_output_limit_and_a_typed_thinking_level():
    pytest.importorskip("google.genai")
    from google.genai import types
    cfg = gm.vertex_config("gemini-3.8-flash", 2048, temperature=0.2, json_mode=True)
    assert cfg.max_output_tokens == 2048 and cfg.thinking_config.thinking_level == types.ThinkingLevel.LOW
    assert cfg.temperature == 0.2 and cfg.response_mime_type == "application/json"
    assert gm.vertex_config("gemini-2.5-flash", 10).thinking_config.thinking_budget == 0


# ---------------------------------------------------------------- reject incomplete replies
@pytest.mark.parametrize("payload,why", [
    (ok_payload('{"script": "HOST: unfin', finish="MAX_TOKENS"), "MAX_TOKENS"),     # cut off, partial JSON
    (ok_payload("", finish="STOP"), "no text"),                                       # empty text
    (ok_payload("   ", finish="STOP"), "no text"),
    (ok_payload("x", finish="SAFETY"), "SAFETY"),
    (ok_payload("x", finish="RECITATION"), "RECITATION"),
    ({"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "only thinking", "thought": True}]}}]}, "no text"),
    ({"candidates": [{"content": {"parts": [{"text": "no finish reason"}]}}]}, "no finish reason"),
    ({"candidates": [{"finishReason": "STOP"}]}, "no text"),                          # an empty candidate
    ({"candidates": []}, "no candidate"),
    ({"promptFeedback": {"blockReason": "SAFETY"}}, "blocked: SAFETY"),
    ({}, "no candidate"),
])
def test_reply_text_raises_unless_the_reply_finished_with_stop_and_has_text(payload, why):
    with pytest.raises(gm.GeminiReplyError, match=re.escape(why)):
        gm.reply_text(payload)


def test_reply_text_returns_the_text_outside_thought_parts():
    p = {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "a"}, {"text": "hidden", "thought": True}, {"text": "b"}]}}]}
    assert gm.reply_text(p) == "ab"


def test_reply_text_reads_sdk_responses_too():
    pytest.importorskip("google.genai")
    from google.genai import types

    def resp(finish, text):
        return types.GenerateContentResponse(model_version="gemini-3.8-flash", candidates=[
            types.Candidate(finish_reason=finish, content=types.Content(parts=[types.Part(text=text)]))])
    assert gm.reply_text(resp(types.FinishReason.STOP, "fine")) == "fine"
    with pytest.raises(gm.GeminiReplyError, match="MAX_TOKENS"):
        gm.reply_text(resp(types.FinishReason.MAX_TOKENS, '{"cut'))
    with pytest.raises(gm.GeminiReplyError, match="SAFETY"):
        gm.reply_text(resp(types.FinishReason.SAFETY, "x"))
    with pytest.raises(gm.GeminiReplyError, match="no text"):
        gm.reply_text(resp(types.FinishReason.STOP, ""))
    assert gm.model_version(resp(types.FinishReason.STOP, "x")) == "gemini-3.8-flash"


def test_generate_rest_raises_on_http_errors_without_the_provider_text_and_keeps_the_key_out_of_the_url():
    post, seen = recording_post({"error": {"status": "RESOURCE_EXHAUSTED", "message": "SECRET-ISH DETAIL"}}, status=429)
    with pytest.raises(gm.GeminiReplyError) as e:
        gm.generate_rest("p", "THE-KEY", caller="t", max_output_tokens=10, post=post)
    assert "HTTP 429" in str(e.value) and "RESOURCE_EXHAUSTED" in str(e.value) and "DETAIL" not in str(e.value)
    assert "THE-KEY" not in seen[0]["url"] and seen[0]["headers"]["x-goog-api-key"] == "THE-KEY"


def test_generate_vertex_raises_on_an_unusable_reply_and_passes_explicit_settings():
    pytest.importorskip("google.genai")
    from google.genai import types
    seen = {}

    class Models:
        def generate_content(self, model, contents, config):
            seen.update(model=model, config=config)
            return types.GenerateContentResponse(candidates=[types.Candidate(finish_reason=types.FinishReason.MAX_TOKENS,
                                                                             content=types.Content(parts=[types.Part(text='{"x')]))])
    with pytest.raises(gm.GeminiReplyError, match="MAX_TOKENS"):
        gm.generate_vertex(NS(models=Models()), "p", caller="t", max_output_tokens=777)
    assert seen["model"] == "gemini-3.8-flash" and seen["config"].max_output_tokens == 777
    assert seen["config"].thinking_config.thinking_level == types.ThinkingLevel.LOW


# ---------------------------------------------------------------- logging
def test_the_log_line_names_models_only_bounded_and_flags_a_substitution(caplog):
    caplog.set_level(logging.INFO, logger="copernicus-podcast")
    reply = ok_payload("PRIVATE REPLY", version="gemini-3.5-flash-lite")
    assert gm.log_model_version("gemini-2.5-flash", reply, "check") == "gemini-3.5-flash-lite"
    gm.log_model_version("models/gemini-3.8-flash", {"modelVersion": "gemini-3.8-flash\n{\"evil\": 1}" + "x" * 200}, "writer")
    lines = [json.loads(r.getMessage()) for r in caplog.records if r.name == "copernicus-podcast"]
    assert [(x["caller"], x["requested"], x["substituted"]) for x in lines] == [("check", "gemini-2.5-flash", True), ("writer", "gemini-3.8-flash", False)]
    assert lines[0]["model_version"] == "gemini-3.5-flash-lite" and len(lines[1]["model_version"]) == 80 and "\n" not in lines[1]["model_version"]
    assert all(r.levelno == logging.INFO for r in caplog.records) and "PRIVATE REPLY" not in caplog.text


# ---------------------------------------------------------------- every caller: the model at request level, and the reply check
def test_each_rest_caller_requests_gemini_model_by_default_and_an_explicit_model_when_given():
    import curated_pipeline as cp
    import enhanced_research_service as ers
    import gemini_generate as gg
    import named_work_check as nw

    for make in (nw.make_gemini_llm_call, cp.make_writer_llm):
        post, seen = recording_post()
        assert run(make("k", post=post)("S", "U")) == '{"a": 1}'
        post2, seen2 = recording_post()
        run(make("k", model="gemini-7-test", post=post2)("S", "U"))
        assert seen[0]["url"].endswith(f"/models/{gm.GEMINI_MODEL}:generateContent")
        assert seen2[0]["url"].endswith("/models/gemini-7-test:generateContent")
        assert seen[0]["body"]["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "low"}
        assert seen[0]["body"]["generationConfig"]["maxOutputTokens"] == 12288

    assert gg.GENERATOR_MODEL == gm.GEMINI_MODEL
    import requests
    seen = []
    orig = requests.post
    try:
        requests.post = lambda url, headers, json, timeout: seen.append((url, json)) or FakeResponse(ok_payload("text"))
        svc = ers.EnhancedResearchService.__new__(ers.EnhancedResearchService)
        svc.google_api_key = "k"
        assert run(svc._call_google_ai("p", max_tokens=8192)) == "text"
    finally:
        requests.post = orig
    assert seen[0][0].endswith(f"/models/{gm.GEMINI_MODEL}:generateContent")
    assert seen[0][1]["generationConfig"]["maxOutputTokens"] == 8192 and seen[0][1]["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "low"}


def test_each_rest_caller_refuses_a_cut_off_reply():
    import curated_pipeline as cp
    import named_work_check as nw
    cut = ok_payload('{"mentions": [{"na', finish="MAX_TOKENS")
    for make in (nw.make_gemini_llm_call, cp.make_writer_llm):
        post, _ = recording_post(cut)
        with pytest.raises(gm.GeminiReplyError, match="MAX_TOKENS"):
            run(make("k", post=post)("S", "U"))


def test_paper_analysis_uses_the_shared_call_with_explicit_settings_and_raises_on_a_cut_off_reply(monkeypatch):
    import paper_processor as pp
    calls = []

    def fake(prompt, key, **kw):
        calls.append(kw)
        raise gm.GeminiReplyError("the reply ended with MAX_TOKENS, not STOP")
    monkeypatch.setattr(gm, "generate_rest", fake)
    paper = pp.ResearchPaper(title="T", authors=["A"], abstract="abs", content="c")
    with pytest.raises(Exception, match="MAX_TOKENS"):
        run(pp.analyze_paper_with_gemini(paper, pp.AnalyzeOptions(focus_areas=[]), "k"))
    assert calls == [{"caller": "paper_processor", "max_output_tokens": pp.PAPER_ANALYSIS_MAX_OUTPUT_TOKENS, "temperature": 0.7, "json_mode": True}]


# ---------------------------------------------------------------- no fallback
def test_a_vertex_failure_raises_and_never_reaches_the_developer_api(monkeypatch):
    import sys
    from unittest.mock import MagicMock
    sys.modules.setdefault("psutil", MagicMock())          # the service imports psutil, which is not installed everywhere
    import services.podcast_generation_service as svc
    from models.podcast import PodcastRequest

    class Broken:
        class models:
            @staticmethod
            def generate_content(**k):
                raise RuntimeError("vertex is down")
    service = svc.PodcastGenerationService(vertex_ai_model=Broken())
    api = []
    monkeypatch.setattr(service, "generate_content_google_api", lambda *a, **k: api.append(1))
    monkeypatch.setattr(service, "generate_content_vertex_ai", lambda request: Broken.models.generate_content())
    with pytest.raises(RuntimeError, match="vertex is down"):
        run(service.generate_research_driven_content(PodcastRequest(topic="t")))
    assert api == []


def test_no_module_falls_back_from_vertex_or_between_models():
    pattern = re.compile(r"falling back to Google AI API|fallback_models|Both Vertex AI and Google AI API|FALLBACK_MODEL")
    hits = [f"{rel}:{n}" for rel, n, line in _code_lines() if pattern.search(line)]
    assert hits == []


# ---------------------------------------------------------------- every call site
# The only places allowed to name a Gemini model, call generateContent or construct an SDK model. Each entry is (file, what is allowed,
# why). Everything else must take its model from gemini_model.GEMINI_MODEL and call through gemini_model.
ALLOWLIST = [
    ("gemini_model.py", "DEFAULT_GEMINI_MODEL", "the one setting"),
    ("gemini_model.py", 'startswith("gemini-2.")', "telling a 2.x model (thinkingBudget) from a 3.x model (thinkingLevel)"),
    ("gemini_model.py", "generate_content(", "the one Vertex call (generate_vertex)"),
    ("gemini_model.py", "REST_URL", "the one Developer-API URL (rest_payload)"),
    ("hostile_referee.py", "ROSTER_B", "the referee's judges are pinned to the models the evaluation measured (copernicus-eval roster B); "
                                       "a GEMINI_MODEL override must not change a judge. Its call still goes through gemini_model."),
    ("scripts/fix1_sandbox.py", "PRICE", "the sandbox's price table, keyed by model name"),
    ("scripts/fix1_sandbox.py", "generativelanguage.googleapis.com", "the sandbox meters requests to the Developer API by host"),
]
CALL_SITE = re.compile(r"['\"](models/)?gemini-\d|\.generate_content\(|GenerativeModel\(|generativelanguage\.googleapis\.com"
                       r"|google\.generativeai|vertexai\.generative_models")


def _code_lines():
    for p in sorted(BACKEND.rglob("*.py")):
        rel = p.relative_to(BACKEND).as_posix()
        if rel.startswith(("tests/", "archive/")) or "/archive/" in rel or "site-packages" in rel:
            continue
        in_doc = False
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            stripped = line.strip()
            quotes = stripped.count('"""') + stripped.count("'''")
            if in_doc or (quotes == 1 and stripped.startswith(('"""', "'''", 'r"""'))):
                if quotes % 2 == 1:
                    in_doc = not in_doc
                continue
            code = line.split("#")[0]
            if code.strip():
                yield rel, n, code


def test_every_gemini_call_site_and_model_name_is_in_gemini_model_or_the_documented_allowlist():
    found = []
    for rel, n, code in _code_lines():
        if CALL_SITE.search(code) and not any(rel == f and allowed in code for f, allowed, _ in ALLOWLIST):
            found.append(f"{rel}:{n}: {code.strip()[:100]}")
    assert found == []


def test_the_allowlist_entries_are_all_still_needed():
    used = {(f, a) for rel, n, code in _code_lines() for f, a, _ in ALLOWLIST if rel == f and a in code and CALL_SITE.search(code)}
    assert used == {(f, a) for f, a, _ in ALLOWLIST}
