"""Deterministic checks between a model's proposed arguments and the person's request.

Scope: this compares *numbers*. It blocks sign flips, values that cannot be traced to the request
(unless ``allow_inferred``) and new values swapped in after a math error. It cannot tell whether a number
was put in the right parameter or whether the right function was chosen. Values the user expressed in a
way not recognised here are blocked too, which costs a clarifying question.
"""

from __future__ import annotations

import math
import re

_NUMBER = re.compile(
    r"(?:(?<![\w.)\]])(?P<sign>[-−–])\s?\$?|\b(?P<word>negative|minus)\s+\$?|(?<![\d.]))"
    r"(?P<num>(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?P<exp>[eE][-+]?\d+)?"
    r"\s?(?P<unit>%|percent\b|bps\b|basis points?\b)?", re.IGNORECASE)
_WORDS = {w: str(i) for i, w in enumerate(
    "one two three four five six seven eight nine ten eleven twelve".split(), 1)}
_WORD = re.compile(r"\b(" + "|".join(_WORDS) + r")\b", re.IGNORECASE)
_PERIOD = re.compile(r"(\d+(?:\.\d+)?)[\s-]*(day|week|month|quarter)s?\b", re.IGNORECASE)
_PER_YEAR = {"day": (365, 252), "week": (52,), "month": (12,), "quarter": (4,)}
_FREQUENCY = {"daily": 252, "weekly": 52, "monthly": 12, "quarterly": 4, "annual": 1, "yearly": 1}
_SCALE = {"%": 0.01, "percent": 0.01, "bps": 1e-4, "basis point": 1e-4, "basis points": 1e-4}


def numbers_in(text: str) -> set[float]:
    """Every value the text can be read as: 20% gives 20 and 0.2; "1,000" gives 1000, 1 and 0."""
    text = _WORD.sub(lambda m: _WORDS[m[1].lower()], text)
    text = re.sub(r"\ban? (?=(?:day|week|month|quarter|year)\b)", "1 ", text, flags=re.IGNORECASE)
    found: set[float] = set()
    for amount, unit in _PERIOD.findall(text):
        found.update(float(amount) / n for n in _PER_YEAR[unit.lower()])
    found.update(float(n) for word, n in _FREQUENCY.items() if word in text.lower())
    for source in (text, text.replace(",", " ")):
        for m in _NUMBER.finditer(source):
            value = float(m["num"].replace(",", "") + (m["exp"] or ""))
            if m["sign"] or m["word"]:
                value = -value
            found.add(value)
            if m["unit"]:
                found.add(value * _SCALE[m["unit"].lower()])
    return found


def _leaves(value, path):
    if isinstance(value, bool):
        return
    if isinstance(value, (int, float)):
        yield path, float(value)
    elif isinstance(value, str):
        try:
            yield path, float(value)
        except ValueError:
            return
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from _leaves(item, f"{path}[{i}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _leaves(item, f"{path}.{key}" if path else str(key))


def _has(numbers: set[float], x: float) -> bool:
    return any(math.isclose(x, n, rel_tol=1e-9, abs_tol=1e-12) for n in numbers)


class Guard:
    """State for one question. `history` holds numbers from earlier questions in the conversation."""

    def __init__(self, request: str, history: set[float] | None = None, allow_inferred: bool = False):
        self.allow_inferred = allow_inferred
        self.current = numbers_in(request)
        self.history = set(history or ())
        self.frozen: dict[str, object] = {}

    def review(self, arguments: dict, defaults: dict | None = None) -> tuple[list[dict], list[str]]:
        """Return (violations, warnings). Any violation means the call must not run."""
        violations, warnings = [], []
        for name, frozen in self.frozen.items():
            if name in arguments and arguments[name] != frozen:
                violations.append({"code": "value_substitution", "parameter": name, "requested": frozen,
                                   "proposed": arguments[name]})
        for path, x in _leaves(arguments, ""):
            if x == 0 or _has(self.current, x) or (defaults or {}).get(path) == x:
                continue
            if _has(self.current, -x):
                violations.append({"code": "possible_sign_change", "parameter": path, "requested": -x, "proposed": x})
            elif _has(self.history, x):
                continue
            elif _has(self.history, -x):
                violations.append({"code": "possible_sign_change", "parameter": path, "requested": -x, "proposed": x})
            elif self.allow_inferred:
                warnings.append(f"{path}={x:g} does not appear in the request")
            else:
                violations.append({"code": "unsupported_value", "parameter": path, "requested": None, "proposed": x})
        return violations, warnings

    def note_math_error(self, arguments: dict) -> None:
        """Freeze the person's own values after a math error, so they cannot be quietly replaced."""
        known = self.current | self.history
        for name, value in arguments.items():
            values = [x for _, x in _leaves(value, name)]
            if values and all(_has(known, x) for x in values):
                self.frozen.setdefault(name, value)
