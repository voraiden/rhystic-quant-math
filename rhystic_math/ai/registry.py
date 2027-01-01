"""Machine-readable registry of every function, derived from the code itself.

A field is null when the source does not document it. Nothing is filled in by guesswork.
"""

from __future__ import annotations

import inspect

from .. import DIVISIONS, metadata
from ..metadata.parameters import lookup
from ._verification import TESTED, VERIFIED
from .core import tools


def status_of(name: str) -> str:
    """Audit status, derived from evidence: a reference check, a correction, or neither."""
    if name in VERIFIED:
        return "corrected" if name in metadata.CORRECTIONS else "verified_against_reference"
    return "under_review"


def record(name: str) -> dict:
    division = next(d for d in DIVISIONS if name in d.__all__)
    fn = getattr(division, name)
    doc = inspect.getdoc(fn) or ""
    entry = tools().get(name)
    signature = inspect.signature(fn)
    props = entry["tool"]["inputSchema"]["properties"] if entry else {}
    returns = signature.return_annotation
    slug = division.__name__.split(".")[-1].replace("_", "-")
    page = f"docs/divisions/{DIVISIONS.index(division) + 1:02d}-{slug}.md"
    meta = metadata.get(name)
    parameters = []
    for p in signature.parameters.values():
        meaning, unit = lookup(name, p.name) or (props.get(p.name, {}).get("description"), None)
        parameters.append({
            "name": p.name,
            "schema": {k: v for k, v in props.get(p.name, {}).items() if k != "description"} or None,
            "required": p.default is p.empty, "description": meaning, "unit": unit})
    native = ".native." in fn.__module__
    return {
        "name": name,
        "division": division.TITLE,
        "signature": f"{name}{signature}",
        "latex": meta["latex"],
        "definition": doc or None,
        "parameters": parameters,
        "output_unit": meta["output_unit"],
        "returns": None if returns is signature.empty else str(returns),
        "domain": meta["domain"],
        "assumptions": meta["assumptions"],
        "failure_cases": meta["failure_cases"],
        "complexity": meta["complexity"],
        "references": meta["references"],
        "documentation": page,
        "examples": [line.strip() for line in doc.splitlines() if line.strip().startswith(">>>")] or None,
        "provenance": "rhystic (AI-assisted)" if native else "inherited from 51bodila/quant-trading-math",
        "verification": {"status": status_of(name), "method": VERIFIED.get(name), "tested": name in TESTED,
                         "correction": meta["corrections"], "reviewed_by_person": False},
        "callable_from_json": entry is not None,
    }


def registry() -> list[dict]:
    return [record(name) for division in DIVISIONS for name in division.__all__]
