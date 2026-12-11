"""The one Gemini model setting (gemini_model.py, copernicus-web #274)."""
import importlib
import json
import logging
import re
from pathlib import Path
from types import SimpleNamespace as NS

import gemini_model as gm

BACKEND = Path(__file__).resolve().parents[2]


def test_the_default_is_gemini_3_8_flash_and_an_env_var_overrides_it(monkeypatch):
    assert gm.DEFAULT_GEMINI_MODEL == "gemini-3.8-flash"
    try:
        monkeypatch.setenv("GEMINI_MODEL", "gemini-9-test")
        assert importlib.reload(gm).GEMINI_MODEL == "gemini-9-test"
        monkeypatch.setenv("GEMINI_MODEL", "  ")
        assert importlib.reload(gm).GEMINI_MODEL == "gemini-3.8-flash"
    finally:
        monkeypatch.delenv("GEMINI_MODEL", raising=False)
        importlib.reload(gm)
    assert gm.GEMINI_MODEL == "gemini-3.8-flash"


def test_thinking_and_output_limit_depend_on_the_model_generation():
    assert gm.thinking_config("gemini-2.5-flash", 0) == {"thinkingBudget": 0}
    assert gm.thinking_config("models/gemini-2.5-flash", 4096) == {"thinkingBudget": 4096}
    assert gm.thinking_config("gemini-3.8-flash", 0) == {"thinkingLevel": "low"}
    assert gm.output_limit("gemini-2.5-flash", 8192) == 8192
    assert gm.output_limit("gemini-3.8-flash", 8192) == 8192 + gm.THINKING_HEADROOM


def test_the_model_version_is_read_from_rest_and_sdk_replies():
    assert gm.model_version({"modelVersion": "gemini-3.8-flash"}) == "gemini-3.8-flash"
    assert gm.model_version({}) is None
    assert gm.model_version(NS(model_version="gemini-3.8-flash-001")) == "gemini-3.8-flash-001"
    assert gm.model_version(NS(_result=NS(model_version="gemini-3.5-flash-lite"))) == "gemini-3.5-flash-lite"
    assert gm.model_version(object()) is None


def test_the_log_line_names_models_only_and_flags_a_substitution(caplog):
    caplog.set_level(logging.INFO, logger="copernicus-podcast")
    reply = {"modelVersion": "gemini-3.5-flash-lite", "candidates": [{"content": {"parts": [{"text": "PRIVATE REPLY"}]}}]}
    assert gm.log_model_version("gemini-2.5-flash", reply, "check") == "gemini-3.5-flash-lite"
    gm.log_model_version("models/gemini-3.8-flash", {"modelVersion": "gemini-3.8-flash"}, "writer")
    lines = [json.loads(r.getMessage()) for r in caplog.records if r.name == "copernicus-podcast"]
    assert [(x["caller"], x["requested"], x["model_version"], x["substituted"]) for x in lines] == [
        ("check", "gemini-2.5-flash", "gemini-3.5-flash-lite", True), ("writer", "gemini-3.8-flash", "gemini-3.8-flash", False)]
    assert all(r.levelno == logging.INFO for r in caplog.records)
    assert "PRIVATE REPLY" not in caplog.text


def test_no_podcast_service_module_names_a_gemini_model_of_its_own():
    """Every caller takes its model from gemini_model.py. The referee's judge roster is the one deliberate exception: its models are named
    by the evaluation (hostile_referee.ROSTER_B)."""
    found = []
    for p in BACKEND.rglob("*.py"):
        rel = p.relative_to(BACKEND).as_posix()
        if rel.startswith(("tests/", "archive/")) or rel in ("gemini_model.py", "hostile_referee.py") or "/archive/" in rel:
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            code = line.split("#")[0]
            if re.search(r"['\"](models/)?gemini-\d", code) and "PRICE" not in code:
                found.append(f"{rel}:{n}")
    assert found == []
