"""MCP server: lets Claude, Cursor or any MCP client call Rhystic Math's tested functions.

Run it with ``rhystic-mcp`` (or ``python -m rhystic_math.mcp_server``). It speaks the
Model Context Protocol over stdio and has no dependencies beyond the library itself.

Every public function in the ten research divisions becomes one tool. The tool's
description is the function's docstring, and its input schema comes from the
signature, so the AI sees the same formula, units and examples a human does.
Functions that take a Python callable (``gradient_descent``, ``jensen_gap``)
cannot be sent as JSON and are left out.
"""

from __future__ import annotations

import inspect
import json
import math
import re
import sys
from typing import Any, Callable

import numpy as np

from . import DIVISIONS, __version__
from .metadata.parameters import lookup

PROTOCOL_VERSION = "2025-06-18"
SERVER_NAME = "rhystic-math"
SERVER_VERSION = __version__


# ---------------------------------------------------------------- schemas

def _schema_for(annotation: Any) -> dict:
    text = annotation if isinstance(annotation, str) else getattr(annotation, "__name__", str(annotation))
    text = text.replace("typing.", "")
    optional = "None" in text or text.startswith("Optional")
    core = re.sub(r"Optional\[(.*)\]", r"\1", text).replace("| None", "").strip()
    if core in ("float",):
        schema: dict = {"type": "number"}
    elif core in ("int",):
        schema = {"type": "integer"}
    elif core in ("str",):
        schema = {"type": "string"}
    elif core in ("bool",):
        schema = {"type": "boolean"}
    elif core == "ArrayLike":
        schema = {"anyOf": [{"type": "number"}, {"type": "array"}], "description": "A number, or a list of numbers."}
    elif core.startswith("Sequence"):
        schema = {"type": "array", "description": "List of numbers (nested lists for a matrix)."}
    else:
        # Unannotated: a number, a list of numbers or a matrix. Leave the type open.
        schema = {"description": "A number, or a list of numbers for many values at once."}
    if optional and "type" in schema:
        schema = {"anyOf": [schema, {"type": "null"}]}
    return schema


def _arg_docs(doc: str) -> dict[str, str]:
    """Pull 'name: text' lines out of a Google-style Args: section."""
    out: dict[str, str] = {}
    m = re.search(r"\n\s*Args:\s*\n(.*?)(\n\s*\n\s*[A-Z][a-z]+:|\n\s*>>>|\Z)", doc, re.S)
    if not m:
        return out
    current = None
    for line in m.group(1).splitlines():
        hit = re.match(r"\s{2,}(\*?\w+)\s*(\([^)]*\))?:\s*(.*)", line)
        if hit and len(line) - len(line.lstrip()) <= 4:
            current = hit.group(1).lstrip("*")
            out[current] = hit.group(3).strip()
        elif current and line.strip():
            out[current] += " " + line.strip()
    return out


def _json_default(value: Any) -> Any:
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    return value


def _accepts_callable(fn: Callable) -> bool:
    for p in inspect.signature(fn).parameters.values():
        if "Callable" in str(p.annotation):
            return True
    return False


def build_tools() -> dict[str, dict]:
    """Return {tool name: {"fn", "tool"}} for every exposable library function."""
    tools: dict[str, dict] = {}
    for division in DIVISIONS:
        for name in sorted(division.__all__):
            fn = getattr(division, name)
            if _accepts_callable(fn):
                continue
            doc = inspect.getdoc(fn) or ""
            docs = _arg_docs("\n" + doc)
            props: dict[str, dict] = {}
            required: list[str] = []
            varargs = None
            for p in inspect.signature(fn).parameters.values():
                if p.kind == p.VAR_POSITIONAL:
                    varargs = p.name
                    props[p.name] = {"type": "array", "items": {"type": "number"},
                                     "description": docs.get(p.name, "List of values.")}
                    required.append(p.name)
                    continue
                schema = dict(_schema_for(p.annotation))
                known = lookup(name, p.name)
                unit = f"{known[0]} [{known[1]}]" if known else ""
                text = ". ".join(t.rstrip(". ") for t in (docs.get(p.name), unit) if t)
                if text:
                    schema["description"] = text
                elif "description" not in schema:
                    schema["description"] = "See the formula in the tool description."
                if p.default is p.empty:
                    required.append(p.name)
                else:
                    schema["default"] = _json_default(p.default)
                props[p.name] = schema
            tools[name] = {
                "fn": fn,
                "varargs": varargs,
                "tool": {
                    "name": name,
                    "title": f"{division.NUMERAL}. {division.TITLE}: {name}",
                    "description": f"[{division.TITLE}] {doc}".strip(),
                    "inputSchema": {"type": "object", "properties": props, "required": required, "additionalProperties": False},
                },
            }
    return tools


# ---------------------------------------------------------------- results

def to_jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return to_jsonable(value.tolist())
    if isinstance(value, (np.floating, float)):
        f = float(value)
        return f if math.isfinite(f) else str(f)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(v) for v in value]
    if hasattr(value, "_asdict"):
        return to_jsonable(value._asdict())
    if hasattr(value, "__dataclass_fields__"):
        return to_jsonable({k: getattr(value, k) for k in value.__dataclass_fields__})
    return value


def _materialise(generator, limit: int = 100_000) -> list:
    """Collect a generator's output, refusing results too large to return."""
    items, size = [], 0
    for item in generator:
        size += sum(np.size(part) for part in (item if isinstance(item, tuple) else (item,)))
        if size > limit:
            raise ValueError(f"result has more than {limit} values; use the Python API")
        items.append(item)
    return items


def _error(text: str, kind: str) -> dict:
    return {"content": [{"type": "text", "text": text}], "isError": True, "_meta": {"rhystic/errorKind": kind}}


def call_tool(tools: dict, name: str, arguments: dict | None) -> dict:
    import time
    import warnings
    from . import __version__
    from .ai.registry import record

    start = time.perf_counter()
    with warnings.catch_warnings(record=True) as messages:
        warnings.simplefilter("always", RuntimeWarning)
        out = _invoke(tools, name, arguments)
    if name in tools and not tools[name].get("discovery"):
        row = record(name)
        out.setdefault("_meta", {}).update(
            elapsed_ms=(time.perf_counter() - start) * 1000,
            warnings=[str(w.message) for w in messages],
            provenance=row["provenance"], verification=row["verification"],
            replay={"version": __version__, "name": name, "arguments": arguments})
    return out


def _invoke(tools: dict, name: str, arguments: dict | None) -> dict:
    entry = tools.get(name)
    if entry is None:
        return _error(f"Unknown tool: {name}", "invalid_input")
    if entry.get("discovery"):
        from .ai.core import dispatch
        response = dispatch(name, arguments, entry["policy"])
        if not response["ok"]:
            return _error(response["error"], response.get("error_kind", "invalid_input"))
        value = response["result"]
        return {"isError": False, "content": [{"type": "text", "text": json.dumps(value)}],
                "structuredContent": value if isinstance(value, dict) else {"result": value},
                "_meta": {k: v for k, v in response.items() if k not in ("result", "ok")}}
    from .ai.core import validate

    try:
        args = dict(validate(entry, arguments))
    except (ValueError, TypeError) as exc:
        return _error(f"{type(exc).__name__}: {exc}", "invalid_input")
    try:
        if entry["varargs"]:
            values = args.pop(entry["varargs"], [])
            result = entry["fn"](*values, **args)
        else:
            result = entry["fn"](**args)
        if inspect.isgenerator(result):
            result = _materialise(result)
    except (ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
        return _error(f"{type(exc).__name__}: {exc}", "math_domain")
    except TypeError as exc:
        return _error(f"{type(exc).__name__}: {exc}", "invalid_input")
    except Exception as exc:  # anything else is a defect in the library, not in the inputs
        return _error(f"{type(exc).__name__}: {exc}", "software_error")
    payload = to_jsonable(result)
    if re.search(r'"(?:nan|inf|-inf)"', json.dumps(payload)):
        import warnings
        warnings.warn("Non-finite result serialized as text", RuntimeWarning)
    text = json.dumps(payload) if not isinstance(payload, str) else payload
    out: dict = {"content": [{"type": "text", "text": text}], "isError": False}
    out["structuredContent"] = payload if isinstance(payload, dict) else {"result": payload}
    return out


# ---------------------------------------------------------------- protocol

INSTRUCTIONS = (
    "Tested quantitative finance functions from Rhystic Math (github.com/voraiden/rhystic-quant-math). "
    "When a question needs a number (option price, greeks, Kelly size, Sharpe t-stat, VaR, "
    "half-life, market impact...), call the matching tool instead of computing it in your head, "
    "then explain the result. Inputs are plain numbers or lists; volatilities and rates are decimals "
    "(0.2 = 20%), time is in years unless the tool says otherwise."
)


def handle(tools: dict, msg: dict) -> dict | None:
    method = msg.get("method")
    mid = msg.get("id")
    if mid is None:  # notification, e.g. notifications/initialized
        return None
    if method == "initialize":
        asked = (msg.get("params") or {}).get("protocolVersion") or PROTOCOL_VERSION
        result = {
            "protocolVersion": asked,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            "instructions": INSTRUCTIONS,
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [t["tool"] for t in tools.values()]}
    elif method == "tools/call":
        params = msg.get("params") or {}
        result = call_tool(tools, params.get("name", ""), params.get("arguments"))
    elif method in ("resources/list", "prompts/list"):
        result = {method.split("/")[0]: []}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def serve(stdin=None, stdout=None, discovery: bool = False, policy=None) -> None:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    tools = build_tools()
    if discovery or policy:
        tools = _discovery_tools(policy)
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            try:
                reply = handle(tools, msg)
            except Exception:
                reply = {"jsonrpc": "2.0", "id": msg.get("id"),
                         "error": {"code": -32603, "message": "Internal error"}}
        if reply is not None:
            stdout.write(json.dumps(reply) + "\n")
            stdout.flush()


def _discovery_tools(policy=None):
    from .ai.core import DISCOVERY_TOOLS
    return {t["name"]: {"discovery": True, "policy": policy, "tool": t} for t in DISCOVERY_TOOLS}


def main() -> None:
    import argparse
    from .ai.review import Review

    parser = argparse.ArgumentParser()
    parser.add_argument("--discovery", action="store_true")
    parser.add_argument("--approval", type=Review.load)
    args = parser.parse_args()
    serve(discovery=args.discovery, policy=args.approval)


if __name__ == "__main__":
    main()
