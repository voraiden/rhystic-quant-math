"""The single source of mathematical metadata. Docstrings hold definitions and examples.

Each entry is (latex, output unit, domain, assumptions, failure cases, reference keys, complexity).
"""

from __future__ import annotations

from .entries import ENTRIES, REFERENCES
from .parameters import PARAMETERS
from .corrections import CORRECTIONS

FIELDS = ("latex", "output_unit", "domain", "assumptions", "failure_cases", "references", "complexity")


def get(name: str) -> dict:
    record = dict(zip(FIELDS, ENTRIES[name]))
    record["references"] = [REFERENCES[k] for k in record["references"].split()]
    record["corrections"] = CORRECTIONS.get(name)
    return record
