"""Validation, resource limits, discovery and execution shared by MCP, REST and agents."""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from typing import Any

from .. import DIVISIONS
from ..metadata.parameters import lookup

MAX_ELEMENTS = 100_000      # numbers in one call, counting nested lists
MAX_COUNT = 1_000_000       # any single integer or count-like argument
MAX_WORK = 5_000_000        # n_steps * n_paths for simulations
MAX_TEXT = 1_000            # characters in a string argument
COUNT_NAMES = {"n", "k", "n_steps", "n_paths", "n_trials", "n_obs", "n_iter", "max_iter", "steps", "trials", "lags", "max_lag"}


@lru_cache(maxsize=1)
def tools() -> dict[str, dict]:
    """The authoritative tool table, built from the division modules."""
    from ..mcp_server import build_tools

    return build_tools()


def _count_elements(value: Any, depth: int = 0) -> int:
    if depth > 4:
        raise ValueError("lists are nested too deeply")
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return 1
    if isinstance(value, (int, float)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("numbers must be finite")
        if abs(value) > 1e18:
            raise ValueError("number is too large")
        return 1
    if isinstance(value, list):
        total = 0
        for item in value:
            total += _count_elements(item, depth + 1)
            if total > MAX_ELEMENTS:
                raise ValueError(f"more than {MAX_ELEMENTS} values")
        return total
    if isinstance(value, dict):
        return _count_elements(list(value.values()), depth)
    raise ValueError(f"unsupported value of type {type(value).__name__}")


def _matches(value: Any, schema: dict) -> bool:
    if "anyOf" in schema:
        return any(_matches(value, option) for option in schema["anyOf"])
    kind = schema.get("type")
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    return {
        None: True,
        "null": value is None,
        "number": number,
        "integer": number and float(value).is_integer(),
        "string": isinstance(value, str),
        "boolean": isinstance(value, bool),
        "array": isinstance(value, list),
        "object": isinstance(value, dict),
    }[kind]


def validate(entry: dict, arguments: Any) -> dict:
    """Return the arguments if they fit the tool's schema and limits, else raise ValueError."""
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        raise ValueError("arguments must be a JSON object")
    schema = entry["tool"]["inputSchema"]
    props = schema["properties"]
    unknown = sorted(set(arguments) - set(props))
    if unknown:
        raise ValueError(f"unknown argument(s) {unknown}; expected {sorted(props)}")
    missing = [name for name in schema["required"] if name not in arguments]
    if missing:
        raise ValueError(f"missing argument(s) {missing}")
    _count_elements(arguments)
    work = 1
    for name, value in arguments.items():
        if not _matches(value, props[name]):
            wanted = props[name].get("type", "value")
            raise ValueError(f"argument '{name}' must be of type {wanted}")
        if isinstance(value, str) and "type" not in props[name] and "anyOf" not in props[name]:
            known = lookup(entry["tool"]["name"], name)
            if not known or known[1] != "text":
                raise ValueError(f"argument '{name}' must be a number or a list, not a string")
        if isinstance(value, str) and len(value) > MAX_TEXT:
            raise ValueError(f"argument '{name}' is too long")
        counted = name in COUNT_NAMES or props[name].get("type") == "integer"
        if counted and name != "seed" and isinstance(value, (int, float)) and abs(value) > MAX_COUNT:
            raise ValueError(f"argument '{name}' exceeds the limit of {MAX_COUNT}")
        if name in ("n_steps", "n_paths") and isinstance(value, (int, float)):
            work *= max(value, 1)
    if entry["tool"]["name"] == "simulate_gamblers_ruin" and arguments.get("target", 0) > 1_000:
        raise ValueError("simulation too large: target above 1000 can take hours")
    if work > MAX_WORK:
        raise ValueError(f"simulation too large: n_steps * n_paths exceeds {MAX_WORK}")
    return arguments


def execute(name: str, arguments: Any) -> dict:
    """Run one function. Returns {"ok": True, "result": ...} or {"ok": False, "error": ...}."""
    from ..mcp_server import call_tool

    out = call_tool(tools(), name, arguments)
    text = out["content"][0]["text"]
    if out["isError"]:
        return {"ok": False, **out["_meta"], "error": text, "error_kind": out["_meta"]["rhystic/errorKind"]}
    return {"ok": True, **out.get("_meta", {}), "result": out["structuredContent"].get("result", out["structuredContent"])
            if isinstance(out["structuredContent"], dict) else out["structuredContent"]}


def _summary(entry: dict) -> str:
    text = entry["tool"]["description"].split("] ", 1)[-1]
    return " ".join(text.split("\n\n")[0].split())


def list_divisions() -> list[dict]:
    return [{"division": d.TITLE, "functions": len(d.__all__), "scope": (d.__doc__ or "").split("\n\n")[1].strip()}
            for d in DIVISIONS]


def search_functions(query: str = "", division: str = "", limit: int = 8) -> list[dict]:
    """Rank functions by how many query words occur in the name or description."""
    words = [w for w in str(query).lower().replace("_", " ").split() if len(w) > 1]
    concepts = {"diversification": "portfolio concentration", "uncertainty": "variance volatility",
                "drawdown": "drawdown equity", "dispersion": "variance", "hedging": "delta",
                "likelihood": "probability", "bankruptcy": "ruin", "tail risk": "shortfall var"}
    for term, expansion in concepts.items():
        if term in " ".join(words):
            words.extend(expansion.split())
    wanted = str(division).lower().replace("_", " ").strip()
    scored = []
    for d in DIVISIONS:
        if wanted and wanted != d.TITLE.lower():
            continue
        for name in d.__all__:
            entry = tools().get(name)
            if entry is None:
                continue
            spaced, text = name.replace("_", " "), entry["tool"]["description"].lower()
            score = sum(3 * (w in spaced.split()) + bool(re.search(rf"\b{re.escape(w)}", text)) for w in words)
            if score or not words:
                scored.append((-score, name, {"name": name, "division": d.TITLE, "summary": _summary(entry)}))
    return [item for _, _, item in sorted(scored, key=lambda t: t[:2])[: max(1, min(int(limit), 40))]]


def describe_function(name: str) -> dict:
    entry = tools().get(name)
    if entry is None:
        return {"error": f"unknown function '{name}'", "similar": [r["name"] for r in search_functions(name, limit=5)]}
    from .. import metadata
    from .registry import record, status_of

    meta = metadata.get(name)
    return {**record(name), "name": name, "description": entry["tool"]["description"], "input_schema": entry["tool"]["inputSchema"],
            "output_unit": meta["output_unit"], "domain": meta["domain"], "assumptions": meta["assumptions"],
            "failure_cases": meta["failure_cases"], "verification": status_of(name)}


def _schema(properties: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": properties, "required": required}


DISCOVERY_TOOLS = [
    {"name": "search_functions", "description": "Find math functions by keywords, e.g. 'kelly bet size'.",
     "inputSchema": _schema({"query": {"type": "string"}, "division": {"type": "string"}}, ["query"])},
    {"name": "describe_function", "description": "Get a function's formula, parameters and units. Do this before calling it.",
     "inputSchema": _schema({"name": {"type": "string"}}, ["name"])},
    {"name": "call_function", "description": "Run a function. 'arguments' is an object of parameter names to values.",
     "inputSchema": _schema({"name": {"type": "string"}, "arguments": {"type": "object"}}, ["name", "arguments"])},
    {"name": "list_divisions", "description": "List the ten research divisions.", "inputSchema": _schema({}, [])},
]


def dispatch(tool: str, arguments: Any, policy=None) -> dict:
    """Execute one discovery tool call from a model, never raising."""
    try:
        if isinstance(arguments, str):
            arguments = json.loads(arguments or "{}")
        if not isinstance(arguments, dict):
            raise ValueError("arguments must be a JSON object")
        if tool == "search_functions":
            return {"ok": True, "result": search_functions(arguments.get("query", ""), arguments.get("division", ""))}
        if tool == "describe_function":
            return {"ok": True, "result": describe_function(str(arguments.get("name", "")))}
        if tool == "list_divisions":
            return {"ok": True, "result": list_divisions()}
        if tool == "call_function":
            inner = arguments.get("arguments", {})
            if isinstance(inner, str):
                inner = json.loads(inner or "{}")
            return (policy.run if policy else execute)(str(arguments.get("name", "")), inner)
        return {"ok": False, "error": f"unknown tool '{tool}'; use one of {[t['name'] for t in DISCOVERY_TOOLS]}"}
    except (ValueError, TypeError) as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}", "error_kind": "invalid_input"}


def openai_tools(definitions: list[dict]) -> list[dict]:
    """Convert tool definitions to the OpenAI / Ollama function format."""
    return [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                              "parameters": t["inputSchema"]}} for t in definitions]
