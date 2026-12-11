"""The Gemini model the podcast service calls, in one place (copernicus-web #274).

Since 2026-12-01 Google has answered requests for the retired name ``gemini-2.5-flash`` with gemini-3.5-flash-lite, and nothing in the
service noticed. Every podcast-service caller now takes its model from GEMINI_MODEL, so a model change is one line (or one env var, without
a deploy of new code), and every call logs the ``modelVersion`` the reply names, so a silent substitution shows in the logs.

This module imports nothing from the service (``config`` builds a Firestore client on import), so any module can use it.

Gemini 3.x models think on every call and cannot switch it off; their thinking tokens are billed as output and count against
maxOutputTokens, and they take ``thinkingLevel`` rather than the 2.5 models' ``thinkingBudget``. ``thinking_config`` gives each model the
form it accepts.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from typing import Any, Dict, Optional

DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"
GEMINI_MODEL = (os.getenv("GEMINI_MODEL") or "").strip() or DEFAULT_GEMINI_MODEL
# Thinking level for Gemini 3.x: "low", as the evaluation pins it for gemini-3.8-flash (copernicus-eval, Gary 2026-12-09).
GEMINI_THINKING_LEVEL = (os.getenv("GEMINI_THINKING_LEVEL") or "").strip() or "low"
# Output tokens a 3.x call adds to a limit that was sized for a reply with thinking off, so that thinking cannot use up the reply's room.
THINKING_HEADROOM = 4096

_log = logging.getLogger("copernicus-podcast")


def is_gemini_2(model: str) -> bool:
    """True for a 2.x model name (with or without the ``models/`` prefix): those take thinkingBudget, not thinkingLevel."""
    return model.split("/")[-1].startswith("gemini-2.")


def thinking_config(model: str, budget_for_2x: int) -> Dict[str, Any]:
    """The thinkingConfig for ``model``: the given budget on a 2.x model, else the pinned thinking level (3.x cannot turn thinking off)."""
    return {"thinkingBudget": budget_for_2x} if is_gemini_2(model) else {"thinkingLevel": GEMINI_THINKING_LEVEL}


def output_limit(model: str, limit_without_thinking: int) -> int:
    """maxOutputTokens for a call whose limit was sized with thinking off: unchanged on a 2.x model, THINKING_HEADROOM more on a 3.x model."""
    return limit_without_thinking + (0 if is_gemini_2(model) else THINKING_HEADROOM)


def model_version(reply: Any) -> Optional[str]:
    """The model that answered, as the reply names it: ``modelVersion`` of a REST payload, or ``model_version`` of an SDK response."""
    if isinstance(reply, dict):
        return reply.get("modelVersion")
    for obj in (reply, getattr(reply, "_result", None)):
        v = getattr(obj, "model_version", None) if obj is not None else None
        if v:
            return str(v)
    return None


def log_model_version(requested: str, reply: Any, caller: str) -> Optional[str]:
    """Log, at INFO, which model answered one call. Only model names and the caller's name are logged: never a prompt, a reply or a key."""
    answered = model_version(reply)
    try:
        _log.info(json.dumps({"timestamp": datetime.utcnow().isoformat(), "level": "INFO", "message": "Gemini reply model",
                              "caller": caller, "requested": requested.split("/")[-1], "model_version": answered,
                              "substituted": bool(answered) and not answered.startswith(requested.split("/")[-1])}))
    except Exception:  # logging must never break a call
        pass
    return answered
