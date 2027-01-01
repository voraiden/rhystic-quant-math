"""Structured mathematical exceptions and warnings.

Every exception is a ``ValueError``, so code written against earlier versions keeps working.
``code`` is stable and safe to switch on; ``function`` and ``parameter`` may be None.
"""

from __future__ import annotations


class RhysticError(ValueError):
    """Base class for every error raised at the mathematical boundary."""

    code = "math_error"

    def __init__(self, message: str, *, function: str | None = None, parameter: str | None = None):
        super().__init__(message)
        self.function = function
        self.parameter = parameter

    def as_dict(self) -> dict:
        return {"code": self.code, "message": str(self), "function": self.function, "parameter": self.parameter}


class InputError(RhysticError):
    """Wrong kind of value: non-finite, non-numeric, complex or ragged."""

    code = "invalid_input"


class DomainError(RhysticError):
    """A well-formed value outside the mathematical domain of the function."""

    code = "domain"


class NumericalError(RhysticError, ArithmeticError):
    """Overflow, a singular system or a result that is not a number."""

    code = "numerical"


class ConvergenceError(NumericalError):
    """An iterative method did not converge."""

    code = "no_convergence"


class NumericalWarning(UserWarning):
    """The result was computed but is numerically fragile (ill-conditioning, tiny sample)."""
