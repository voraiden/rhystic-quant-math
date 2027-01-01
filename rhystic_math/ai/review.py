"""Trusted host policy. Never take an approval from model output."""

import json
from pathlib import Path

from .core import execute, tools, validate
from .registry import record


def units(name, arguments):
    known = {p["name"]: p["unit"] for p in record(name)["parameters"]}
    return {key: known[key] or "unspecified" for key in arguments}


def preview(request, name, arguments):
    if not isinstance(request, str) or not request.strip() or name not in tools():
        raise ValueError("Provide the original request and a known tool")
    if not isinstance(arguments, dict):
        raise ValueError("Expected named arguments")
    validate(tools()[name], arguments)
    return {"request": request, "name": name, "arguments": arguments,
            "units": units(name, arguments), "confirmed": False}


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


class Review:
    def __init__(self, approval, log):
        self.approval = json.loads(canonical(approval))
        self.log = Path(log)

    @classmethod
    def load(cls, path):
        path = Path(path)
        return cls(json.loads(path.read_text(encoding="utf-8-sig")), path.with_suffix(".audit.jsonl"))

    def run(self, name, arguments):
        approved = self.approval
        request = approved.get("request")
        try:
            proposal = preview(request, name, arguments)
            proposal["confirmed"] = True
            if canonical(proposal) != canonical(approved):
                raise ValueError("Inspect name, values and units, then confirm the exact proposal")
        except (ValueError, TypeError, KeyError) as exc:
            out = {"ok": False, "error_kind": "confirmation_required", "error": str(exc)}
        else:
            out = execute(name, arguments)
        with self.log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"approval": approved, "name": name, "proposed": arguments, "output": out}) + "\n")
        return out


def invoke(call, policy):
    """Accept native JSON proposals or an OpenAI/Ollama function call."""
    from .core import dispatch

    try:
        fn = call.get("function", call)
        args = fn["arguments"]
        if isinstance(args, str):
            args = json.loads(args)
        if fn["name"] in tools():
            return policy.run(fn["name"], args)
        return dispatch(fn["name"], args, policy)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return {"ok": False, "error_kind": "invalid_input", "error": str(exc)}
