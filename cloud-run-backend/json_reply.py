"""Decode the structured part of a model's reply, strictly (copernicus-web #274, Codex review 6301014915).

A reply is decoded as exactly one JSON value. The only change made to the text is removing one Markdown code fence around the whole reply
(```json ... ```). Nothing is repaired or salvaged: no object is cut out of surrounding prose, no backslash is re-escaped, no truncated
text is closed, no missing field is filled in. Malformed, truncated or incomplete output raises StructuredReplyError, naming the caller.
The Gemini calls that expect JSON ask for it in JSON mode (responseMimeType application/json), so a well-formed reply needs no repair.

``expect`` checks the top-level type; ``required`` maps field names to the type (or tuple of types) each must have, and a missing field,
an empty string or a wrongly typed value raises.
"""
import json
import re
from typing import Any, Dict, Optional, Tuple, Type, Union

_FENCE = re.compile(r"^\s*```[a-zA-Z0-9_-]*\s*\n(.*)\n\s*```\s*$", re.DOTALL)

TypeSpec = Union[Type, Tuple[Type, ...]]


class StructuredReplyError(ValueError):
    """A model reply that is not the structured value its caller needs: not JSON, cut off, the wrong type, or missing a field."""


_JSON_NAMES = {dict: "a JSON object", list: "a JSON array", str: "a string", int: "a number", float: "a number", bool: "true or false",
               type(None): "null"}


def _type_name(t: TypeSpec) -> str:
    names = [_JSON_NAMES.get(x, x.__name__) for x in (t if isinstance(t, tuple) else (t,))]
    return " or ".join(dict.fromkeys(names))


def parse_json_reply(text: str, caller: str = "model reply", expect: Optional[TypeSpec] = None,
                     required: Optional[Dict[str, TypeSpec]] = None) -> Any:
    t = (text or "").strip()
    m = _FENCE.match(t)
    if m:
        t = m.group(1).strip()
    if not t:
        raise StructuredReplyError(f"{caller}: the reply is empty")
    try:
        data = json.loads(t)
    except json.JSONDecodeError as e:
        raise StructuredReplyError(f"{caller}: the reply is not valid JSON ({e.msg} at line {e.lineno} column {e.colno})")
    if required is not None and expect is None:
        expect = dict
    if expect is not None and not isinstance(data, expect):
        raise StructuredReplyError(f"{caller}: the reply is {_type_name(type(data))}, not {_type_name(expect)}")
    for name, kind in (required or {}).items():
        if name not in data:
            raise StructuredReplyError(f"{caller}: the reply lacks the field {name!r}")
        value = data[name]
        if isinstance(value, bool) and not (kind is bool or (isinstance(kind, tuple) and bool in kind)):
            raise StructuredReplyError(f"{caller}: the field {name!r} is true or false, not {_type_name(kind)}")
        if not isinstance(value, kind):
            raise StructuredReplyError(f"{caller}: the field {name!r} is {_type_name(type(value))}, not {_type_name(kind)}")
        if isinstance(value, str) and not value.strip():
            raise StructuredReplyError(f"{caller}: the field {name!r} is empty")
    return data
