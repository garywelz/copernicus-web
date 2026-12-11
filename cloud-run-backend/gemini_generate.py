"""The script generator's call to Gemini (fix 6).

Until now the live path called ``genai.GenerativeModel(...).generate_content(prompt)`` with no generation config at all (the 0.8 temperature
and 16,384-token limit written elsewhere in the service belong to the Vertex branch, which is disabled): the model's default temperature, an
output limit it chooses, dynamic thinking of up to about 15,000 hidden tokens, and a reply that was free text which sometimes stopped after
the script (no description) or inside an unterminated string. This module makes the call explicitly:

- temperature 0.8 and top_p 0.95, as the other branches of the service intend;
- JSON mode with a schema that requires title, script, description and keywords, so a reply is valid JSON that has every field;
- maxOutputTokens 16,384 (a normal reply is 1,500 to 5,000 tokens) and, on a 2.x model, a thinking budget of 4,096 tokens, set the way the
  paper-analysis calls set theirs (REST thinkingConfig; the older SDK has no field for it). The model is gemini_model.GEMINI_MODEL
  (gemini-3.8-flash since #274), which takes thinkingLevel "low" instead. A reply that does not end with STOP is an error.

Nothing here knows about podcasts; a failure raises ModelReplyError, which the caller treats as a model error (retried without using a
content attempt).
"""
from __future__ import annotations

import json
from typing import Any, Dict

from gemini_model import GEMINI_MODEL, GeminiReplyError, log_model_version, reply_text, rest_payload, rest_request
from json_reply import StructuredReplyError, parse_json_reply

GENERATOR_MODEL = GEMINI_MODEL   # gemini_model.py; the old 2.5-pro fallback is gone (#274)
TEMPERATURE = 0.8
TOP_P = 0.95
MAX_OUTPUT_TOKENS = 16384
THINKING_BUDGET = 4096           # 2.x models only; a 3.x model gets the pinned thinking level (gemini_model.thinking_config)
REQUIRED_KEYS = ("title", "script", "description", "keywords")
SCHEMA: Dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "title": {"type": "STRING"},
        "script": {"type": "STRING"},
        "description": {"type": "STRING"},
        "keywords": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": list(REQUIRED_KEYS),
}


class ModelReplyError(GeminiReplyError):
    """The model did not give a usable reply (HTTP error, blocked, cut off, not JSON, a field missing)."""


def generation_config(model: str = GENERATOR_MODEL) -> Dict[str, Any]:
    return build_request("", model)["generationConfig"]


def build_request(prompt: str, model: str = GENERATOR_MODEL) -> Dict[str, Any]:
    return rest_request(prompt, model, MAX_OUTPUT_TOKENS, temperature=TEMPERATURE, top_p=TOP_P, schema=SCHEMA, thinking_budget_2x=THINKING_BUDGET)


def parse_reply(payload: Dict[str, Any]) -> str:
    """The JSON text of a successful reply, or ModelReplyError. The finish reason and the text are checked by gemini_model.reply_text, as
    for every Gemini call; then the reply must be a JSON object with every required field."""
    try:
        text = reply_text(payload)
    except GeminiReplyError as e:
        raise ModelReplyError(str(e))
    # The decoded episode, written back as plain JSON: a fenced reply the decoder accepts is accepted by every caller, including one that
    # reads the result with json.loads (Codex review 6301428832)
    return json.dumps(decode_episode(text, "gemini_generate", keywords=True), ensure_ascii=False)


EPISODE_FIELDS = {"title": str, "script": str, "description": str}


def decode_episode(text: str, caller: str, keywords: bool = False) -> Dict[str, Any]:
    """A generated episode, decoded strictly (json_reply.parse_json_reply; Codex review 6301014915): one JSON object with a non-empty string
    title, script and description (and, when ``keywords``, a list of strings). Nothing is repaired, extracted from prose or filled in:
    anything else raises ModelReplyError naming ``caller``."""
    required: Dict[str, Any] = dict(EPISODE_FIELDS)
    if keywords:
        required["keywords"] = list
    try:
        data = parse_json_reply(text, caller=caller, required=required)
    except StructuredReplyError as e:
        raise ModelReplyError(str(e))
    if keywords and not all(isinstance(k, str) for k in data["keywords"]):
        raise ModelReplyError(f"{caller}: every keyword must be a string")
    return data


def check_fields(data: Any, caller: str = "episode") -> Dict[str, Any]:
    """An already-decoded episode must have the same typed fields as decode_episode requires (keywords included); else ModelReplyError."""
    return decode_episode(json.dumps(data), caller, keywords=True)


def generate_json_reply(prompt: str, api_key: str, model: str = GENERATOR_MODEL, timeout: int = 300, post=None) -> str:
    """One generateContent call (blocking). Returns the reply's JSON text or raises ModelReplyError."""
    try:
        payload = rest_payload(build_request(prompt, model), api_key, model, timeout=timeout, post=post)
    except GeminiReplyError as e:
        raise ModelReplyError(str(e))
    log_model_version(model, payload, "gemini_generate")
    return parse_reply(payload)
