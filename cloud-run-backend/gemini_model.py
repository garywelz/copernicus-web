"""The Gemini model the podcast service calls, how it is called, and what counts as a usable reply, in one place (copernicus-web #274).

Since 2026-12-01 Google has answered requests for the retired name ``gemini-2.5-flash`` with gemini-3.5-flash-lite, and nothing in the
service noticed. Now:

- every podcast-service caller takes its model from GEMINI_MODEL, so a model change is one line (or one env var);
- every call sets its settings explicitly: an output limit chosen for its task, and the thinking setting (``thinkingLevel`` "low" on a
  3.x model, which cannot switch thinking off and otherwise thinks at MEDIUM; ``thinkingBudget`` on a 2.x model);
- every reply goes through ``reply_text``, which raises unless the reply finished with STOP and has non-empty text, so a cut-off
  (MAX_TOKENS), blocked (SAFETY, RECITATION...) or empty reply is an error, never text that flows on;
- every call logs the ``modelVersion`` the reply names, so a silent substitution shows in the logs;
- there is no fallback: a failed call raises. It does not switch models or switch from Vertex to the Developer API.

Two transports: ``generate_rest`` (the Developer API with the Google AI key, used by every production path) and ``generate_vertex``
(google-genai with ``vertexai=True``; Vertex is switched off in production). The old ``google.generativeai`` and
``vertexai.generative_models`` SDKs are no longer used for Gemini calls.

This module imports nothing from the service (``config`` builds a Firestore client on import), so any module can use it.
"""
from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime
from typing import Any, Dict, Optional

DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"


def model_from_env(environ=os.environ) -> str:
    """GEMINI_MODEL from the environment, or the default when it is unset or blank."""
    return (environ.get("GEMINI_MODEL") or "").strip() or DEFAULT_GEMINI_MODEL


GEMINI_MODEL = model_from_env()
# Thinking level for Gemini 3.x: "low", as the evaluation pins it for gemini-3.8-flash (copernicus-eval, Gary 2026-12-09).
GEMINI_THINKING_LEVEL = (os.getenv("GEMINI_THINKING_LEVEL") or "").strip() or "low"
# Vertex location for google-genai clients. Gemini 3.8 Flash is not offered in us-central1 (Codex review 6300684518); unverified, as
# Vertex is switched off in production.
GEMINI_VERTEX_LOCATION = (os.getenv("GEMINI_VERTEX_LOCATION") or "").strip() or "global"

REST_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

_log = logging.getLogger("copernicus-podcast")
_SAFE_NAME = re.compile(r"[^A-Za-z0-9._/:-]")


class GeminiReplyError(RuntimeError):
    """A Gemini call that gave no usable reply: an HTTP or transport error, no candidate, a finish reason other than STOP, or no text."""


def is_gemini_2(model: str) -> bool:
    """True for a 2.x model name (with or without the ``models/`` prefix): those take thinkingBudget, not thinkingLevel."""
    return model.split("/")[-1].startswith("gemini-2.")


def thinking_config(model: str, budget_for_2x: int, level: Optional[str] = None) -> Dict[str, Any]:
    """The REST thinkingConfig for ``model``: the given budget on a 2.x model, else a thinking level. The level is the pinned
    GEMINI_THINKING_LEVEL ("low") unless the caller names one explicitly (only the referee's Gemini judge does: "medium")."""
    return {"thinkingBudget": budget_for_2x} if is_gemini_2(model) else {"thinkingLevel": level or GEMINI_THINKING_LEVEL}


# ---------------------------------------------------------------- the reply
def _get(obj: Any, *names: str) -> Any:
    """A field of a REST payload (dict, camelCase) or an SDK object (attributes, snake_case)."""
    for n in names:
        v = obj.get(n) if isinstance(obj, dict) else getattr(obj, n, None)
        if v is not None:
            return v
    return None


def finish_reason(candidate: Any) -> Optional[str]:
    """The candidate's finish reason as a name ("STOP", "MAX_TOKENS"...), from a REST string or an SDK enum."""
    f = _get(candidate, "finishReason", "finish_reason")
    if f is None:
        return None
    return getattr(f, "name", None) or str(f)


def reply_text(reply: Any) -> str:
    """The text of a usable reply, or GeminiReplyError. Usable means: a candidate, finish reason STOP, and non-empty text outside the
    thought parts. Used by every Gemini caller, for REST payloads and SDK responses alike."""
    cands = _get(reply, "candidates") or []
    if not cands:
        fb = _get(reply, "promptFeedback", "prompt_feedback")
        block = _get(fb, "blockReason", "block_reason") if fb is not None else None
        raise GeminiReplyError("no candidate in the reply" + (f" (blocked: {getattr(block, 'name', None) or block})" if block else ""))
    cand = cands[0]
    finish = finish_reason(cand)
    if finish != "STOP":
        raise GeminiReplyError(f"the reply ended with {finish or 'no finish reason'}, not STOP")
    parts = _get(_get(cand, "content") or {}, "parts") or []
    text = "".join((_get(p, "text") or "") for p in parts if not _get(p, "thought"))
    if not text.strip():
        raise GeminiReplyError("the reply has no text")
    return text


# ---------------------------------------------------------------- logging
def model_version(reply: Any) -> Optional[str]:
    """The model that answered, as the reply names it: ``modelVersion`` of a REST payload, or ``model_version`` of an SDK response."""
    v = _get(reply, "modelVersion", "model_version")
    return str(v) if v else None


def _bounded(name: Optional[str]) -> Optional[str]:
    """A model name fit for a log line: only name characters, at most 80 of them (the requested name is configurable, the answered one
    comes from the provider)."""
    return None if name is None else _SAFE_NAME.sub("?", str(name))[:80]


def log_model_version(requested: str, reply: Any, caller: str) -> Optional[str]:
    """Log, at INFO, which model answered one call. Only model names and the caller's fixed label are logged: never a prompt, a reply or
    a key."""
    answered = _bounded(model_version(reply))
    asked = _bounded(requested.split("/")[-1])
    try:
        _log.info(json.dumps({"timestamp": datetime.utcnow().isoformat(), "level": "INFO", "message": "Gemini reply model",
                              "caller": caller, "requested": asked, "model_version": answered,
                              "substituted": bool(answered) and not answered.startswith(asked)}))
    except Exception:  # logging must never break a call
        pass
    return answered


# ---------------------------------------------------------------- REST (the Developer API)
def generation_config(model: str, max_output_tokens: int, *, temperature: Optional[float] = None, top_p: Optional[float] = None,
                      json_mode: bool = False, schema: Optional[Dict[str, Any]] = None, thinking_budget_2x: int = 0,
                      thinking_level: Optional[str] = None) -> Dict[str, Any]:
    """An explicit REST generationConfig: output limit and thinking always set; temperature, topP and JSON mode when given. ``thinking_level``
    overrides the pinned level on a 3.x model (the referee's Gemini judge only)."""
    gc: Dict[str, Any] = {"maxOutputTokens": int(max_output_tokens),
                          "thinkingConfig": thinking_config(model, thinking_budget_2x, thinking_level)}
    if temperature is not None:
        gc["temperature"] = temperature
    if top_p is not None:
        gc["topP"] = top_p
    if json_mode or schema is not None:
        gc["responseMimeType"] = "application/json"
    if schema is not None:
        gc["responseSchema"] = schema
    return gc


def rest_request(prompt: str, model: str, max_output_tokens: int, *, system: Optional[str] = None, **settings: Any) -> Dict[str, Any]:
    body: Dict[str, Any] = {"contents": [{"parts": [{"text": prompt}]}],
                            "generationConfig": generation_config(model, max_output_tokens, **settings)}
    if system is not None:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    return body


def rest_payload(body: Dict[str, Any], api_key: str, model: str, *, timeout: int = 180, post=None) -> Dict[str, Any]:
    """Send one generateContent request; the parsed payload, or GeminiReplyError. The key goes in a header, never the URL; an error names
    the HTTP status and the provider's error status, never the provider's error text."""
    import requests
    send = post or requests.post
    try:
        r = send(REST_URL.format(model=model), headers={"x-goog-api-key": api_key, "Content-Type": "application/json"}, json=body,
                 timeout=timeout)
    except requests.RequestException as e:
        raise GeminiReplyError(f"{model}: {type(e).__name__}")
    if r.status_code != 200:
        status = None
        try:
            status = ((r.json() or {}).get("error") or {}).get("status")
        except Exception:
            pass
        raise GeminiReplyError(f"{model} answered HTTP {r.status_code}" + (f" ({_bounded(status)})" if status else ""))
    try:
        return r.json()
    except ValueError:
        raise GeminiReplyError(f"{model}: the reply is not JSON")


def generate_rest(prompt: str, api_key: str, *, caller: str, max_output_tokens: int, model: Optional[str] = None,
                  system: Optional[str] = None, timeout: int = 180, post=None, **settings: Any) -> str:
    """One Developer-API call with explicit settings. Returns the reply's text, or raises GeminiReplyError. No fallback."""
    model = model or GEMINI_MODEL
    payload = rest_payload(rest_request(prompt, model, max_output_tokens, system=system, **settings), api_key, model, timeout=timeout, post=post)
    log_model_version(model, payload, caller)
    return reply_text(payload)


# ---------------------------------------------------------------- Vertex (google-genai)
def vertex_config(model: str, max_output_tokens: int, *, temperature: Optional[float] = None, top_p: Optional[float] = None,
                  json_mode: bool = False, thinking_budget_2x: int = 0):
    """An explicit google-genai GenerateContentConfig: output limit and a typed ThinkingConfig always set."""
    from google.genai import types
    thinking = (types.ThinkingConfig(thinking_budget=thinking_budget_2x) if is_gemini_2(model)
                else types.ThinkingConfig(thinking_level=GEMINI_THINKING_LEVEL.upper()))
    kw: Dict[str, Any] = {"max_output_tokens": int(max_output_tokens), "thinking_config": thinking}
    if temperature is not None:
        kw["temperature"] = temperature
    if top_p is not None:
        kw["top_p"] = top_p
    if json_mode:
        kw["response_mime_type"] = "application/json"
    return types.GenerateContentConfig(**kw)


def vertex_client():
    """A google-genai client on Vertex AI (project from GCP_PROJECT_ID, location GEMINI_VERTEX_LOCATION)."""
    from google import genai
    return genai.Client(vertexai=True, project=os.getenv("GCP_PROJECT_ID", "regal-scholar-453620-r7"), location=GEMINI_VERTEX_LOCATION)


def generate_vertex(client: Any, prompt: str, *, caller: str, max_output_tokens: int, model: Optional[str] = None, **settings: Any) -> str:
    """One Vertex call through a google-genai client, with explicit settings. Returns the reply's text, or raises (GeminiReplyError for an
    unusable reply; the SDK's own error for a failed call). No fallback."""
    model = (model or GEMINI_MODEL).split("/")[-1]
    response = client.models.generate_content(model=model, contents=prompt, config=vertex_config(model, max_output_tokens, **settings))
    log_model_version(model, response, caller)
    return reply_text(response)
