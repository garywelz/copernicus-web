"""Decode the structured part of a model's reply, strictly (copernicus-web #274, Codex review 6301014915).

A reply is decoded as exactly one JSON value, and a key repeated in any one object is an error. The only change made to the text is removing one Markdown code fence around the whole reply
(```json ... ```). Nothing is repaired or salvaged: no object is cut out of surrounding prose, no backslash is re-escaped, no truncated
text is closed, no missing field is filled in. Malformed, truncated or incomplete output raises StructuredReplyError, naming the caller.
The Gemini calls that expect JSON ask for it in JSON mode (responseMimeType application/json), so a well-formed reply needs no repair.

``expect`` checks the top-level type; ``required`` maps field names to the type (or tuple of types) each must have, and a missing field,
an empty string or a wrongly typed value raises.
"""
import json
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple, Type, Union

_FENCE = re.compile(r"^\s*```[a-zA-Z0-9_-]*\s*\n(.*)\n\s*```\s*$", re.DOTALL)

TypeSpec = Union[Type, Tuple[Type, ...]]


class StructuredReplyError(ValueError):
    """A model reply that is not the structured value its caller needs: not JSON, cut off, the wrong type, or missing a field."""


class _DuplicateKey(ValueError):
    def __init__(self, key: str):
        super().__init__(key)
        self.key = key


def _no_duplicate_keys(pairs):
    """object_pairs_hook for json.loads: a key repeated in one object, at any nesting level, is an error. json.loads would otherwise keep
    the last value silently, so {"objections": [<malformed>], "objections": []} would read as "no objections" (Codex review 6301662212)."""
    out = {}
    for key, value in pairs:
        if key in out:
            raise _DuplicateKey(key)
        out[key] = value
    return out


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
        data = json.loads(t, object_pairs_hook=_no_duplicate_keys)
    except _DuplicateKey as e:
        raise StructuredReplyError(f"{caller}: the reply repeats the key {e.key[:60]!r} in one object")
    except json.JSONDecodeError as e:
        raise StructuredReplyError(f"{caller}: the reply is not valid JSON ({e.msg} at line {e.lineno} column {e.colno})")
    if required is not None and expect is None:
        expect = dict
    if expect is not None and not isinstance(data, expect):
        raise StructuredReplyError(f"{caller}: the reply is {_type_name(type(data))}, not {_type_name(expect)}")
    if required:
        check_object(data, caller, required, what="the reply")
    return data


def check_object(value: Any, caller: str, required: Dict[str, TypeSpec], empty_ok: Sequence[str] = (), what: str = "the entry") -> Dict[str, Any]:
    """One decoded object (a whole reply, or one entry of a list in it) must be a JSON object with every required field, each of its type.
    A string field must be non-empty unless it is named in ``empty_ok``. Anything else raises StructuredReplyError naming ``caller``.
    Use it on EVERY entry of a list: one malformed entry fails the whole reply, never only that entry (Codex review 6301428832)."""
    if not isinstance(value, dict):
        raise StructuredReplyError(f"{caller}: {what} is {_type_name(type(value))}, not a JSON object")
    for name, kind in required.items():
        if name not in value:
            raise StructuredReplyError(f"{caller}: {what} lacks the field {name!r}")
        v = value[name]
        if isinstance(v, bool) and not (kind is bool or (isinstance(kind, tuple) and bool in kind)):
            raise StructuredReplyError(f"{caller}: the field {name!r} is true or false, not {_type_name(kind)}")
        if not isinstance(v, kind):
            raise StructuredReplyError(f"{caller}: the field {name!r} is {_type_name(type(v))}, not {_type_name(kind)}")
        if isinstance(v, str) and not v.strip() and name not in empty_ok:
            raise StructuredReplyError(f"{caller}: the field {name!r} is empty")
    return value


def check_string_list(values: Any, caller: str, name: str) -> List[str]:
    """Every item of a list field must be a string; else StructuredReplyError."""
    if not isinstance(values, list) or not all(isinstance(x, str) for x in values):
        raise StructuredReplyError(f"{caller}: every item of {name!r} must be a string")
    return values
