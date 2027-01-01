"""The mathematical boundary applied to every public function.

It rejects non-finite, non-numeric and out-of-domain arguments, turns numerical failures into
:mod:`rhystic_math.errors` types and refuses to return NaN (or an unexpected infinity).
Nothing is clipped, coerced or repaired.
"""

from __future__ import annotations

import functools
import inspect
import math
import warnings

import numpy as np

from .errors import DomainError, InputError, NumericalError, NumericalWarning, RhysticError

# Tolerances used across the library, in one place.
TOLERANCES = {
    "probability_sum": 1e-8,      # absolute error allowed in a distribution's total
    "symmetry_relative": 1e-8,    # |A - A'| relative to the entry
    "psd_relative": 1e-8,         # most negative eigenvalue, relative to the largest
    "definite_relative": 1e-12,   # smallest eigenvalue for "positive definite", relative
    "ill_conditioned": 1e8,       # condition number above which a NumericalWarning is issued
}

# Parameters that are text. Any other string argument is rejected rather than converted.
TEXT_PARAMETERS = {"kind", "side"}

# Results that may legitimately be infinite.
MAY_BE_INFINITE = {"condition_number", "half_life_from_series", "kl_divergence", "expected_duration"}

# Domain rules by parameter name: (low, high, low_is_open, high_is_open).
_NONNEGATIVE = (0, None, False, False)
_POSITIVE = (0, None, True, False)
_UNIT = (0, 1, False, False)
_OPEN_UNIT = (0, 1, True, True)
_COMMON = {
    "confidence": _OPEN_UNIT,
    "alpha": None,  # ambiguous name (GARCH coefficient, CAPM alpha, test level): set per function
    "periods_per_year": _POSITIVE,
    "p_values": _UNIT,
    "n_paths": (1, None, False, False),
}
_WARN_MATRIX = {"min_variance_weights": "sigma", "mean_variance_weights": "cov",
                "mean_variance_weights_budget": "cov"}

# Rules for particular functions: {function: {parameter: rule}}.
CONSTRAINTS: dict[str, dict[str, tuple]] = {}


# Parameters that count things. A float with an integral value (10.0) is converted, 10.5 is rejected.
INTEGER_PARAMETERS = {"nlags", "lags", "lag", "n_steps", "n_paths", "n_iter", "n_states", "seed", "ddof", "horizon",
                      "max_lag", "steps", "max_iter", "bins", "n_splits", "purge", "embargo", "train_size",
                      "test_size", "successes", "trials", "exceptions"}
# The same, where the name alone does not say so: {function: parameters}.
INTEGER_FOR: dict[str, set[str]] = {
    "pca_components": {"k"}, "geometric_pmf": {"k"}, "gamblers_ruin_unfair": {"start", "target"},
    "simulate_gamblers_ruin": {"start", "target"}, "bonferroni_alpha": {"n_tests"},
    "mackinnon_coint_crit": {"n_obs"}, "probabilistic_sharpe_ratio": {"n_obs"},
    "deflated_sharpe_ratio": {"n_obs"}, "coupon_collector_expectation": {"n"}, "expected_fixed_points": {"n"},
}
# Matrix parameters that must be symmetric positive semi-definite.
PSD_PARAMETERS: dict[str, set[str]] = {
    "shrink_covariance": {"sample", "target"}, "scaled_identity_target": {"sample"},
    "constant_correlation_target": {"sample"},
}
# Raw moments must satisfy Pearson's inequality kurtosis >= skew^2 + 1.
MOMENT_FUNCTIONS = {"probabilistic_sharpe_ratio", "deflated_sharpe_ratio", "min_track_record_length"}


def constrain(names: str, **rules) -> None:
    for name in names.split():
        CONSTRAINTS.setdefault(name, {}).update(rules)


constrain("mid_price spread_bps half_spread_cost_bps weighted_mid", bid=_POSITIVE, ask=_POSITIVE)
constrain("reservation_price as_quotes", mid=_POSITIVE)
constrain("vwap twap roll_spread", prices=_POSITIVE)
constrain("implementation_shortfall", fill_prices=_POSITIVE, decision_price=_POSITIVE, final_price=_POSITIVE,
          total_quantity=_NONNEGATIVE)
constrain("parity_gap", call=_NONNEGATIVE, put=_NONNEGATIVE)
constrain("parity_gap put_from_call call_from_put", S=_POSITIVE, K=_POSITIVE, T=_NONNEGATIVE)
constrain("gamma_pnl breakeven_move", S=_POSITIVE)
constrain("option_pnl_taylor", dt=_NONNEGATIVE)
constrain("is_positive_semidefinite", tol=_NONNEGATIVE)
constrain("fit_gaussian_hmm", n_iter=(1, None, False, False), n_states=(1, None, False, False))
constrain("survivorship_bias", survived=_UNIT)


def constraints(name: str, parameters) -> dict[str, tuple]:
    """The declared domain rules that apply to one function, for documentation and interfaces."""
    found = {p: _COMMON[p] for p in parameters if _COMMON.get(p)}
    found.update(CONSTRAINTS.get(name, {}))
    return found


def describe(rule: tuple) -> str:
    low, high, low_open, high_open = rule
    left = "(" if low_open else "["
    right = ")" if high_open or high is None else "]"
    return f"{left}{low}, {'inf' if high is None else high}{right}"


def _check_value(function: str, parameter: str, value):
    """Return the value as a float array if it is numeric, or None if there is nothing to check."""
    fail = functools.partial(InputError, function=function, parameter=parameter)
    if value is None or callable(value):
        return None
    if isinstance(value, str):
        if parameter in TEXT_PARAMETERS:
            return None
        raise fail(f"{parameter} must be a number or a list of numbers, not a string")
    if isinstance(value, dict):
        raise fail(f"{parameter} must be a number or a list of numbers")
    if isinstance(value, np.ma.MaskedArray) and np.ma.is_masked(value):
        raise fail(f"{parameter} must not contain masked values")
    if inspect.isgenerator(value):
        raise fail(f"{parameter} must be a list or array, not a generator")
    try:
        array = np.asarray(value)
        if array.dtype.kind in "cSU":
            raise fail(f"{parameter} must be real numbers")
        array = array.astype(float)
    except RhysticError:
        raise
    except (TypeError, ValueError, OverflowError) as exc:
        raise fail(f"{parameter} must be a rectangular array of numbers") from exc
    if not np.all(np.isfinite(array)):
        raise fail(f"{parameter} must be finite")
    return array


def _check_rule(function: str, parameter: str, array: np.ndarray, rule: tuple) -> None:
    low, high, low_open, high_open = rule
    bad = array <= low if low_open else array < low
    if high is not None:
        bad |= array >= high if high_open else array > high
    if np.any(bad):
        raise DomainError(f"{parameter} must be in {describe(rule)}", function=function, parameter=parameter)


def _as_integer(function: str, parameter: str, value):
    if value is None:
        return value
    if np.ndim(value) != 0 or float(value) != math.floor(float(value)):
        raise DomainError(f"{parameter} must be an integer", function=function, parameter=parameter)
    if parameter == "seed" and value < 0:
        raise DomainError("seed must be non-negative", function=function, parameter=parameter)
    return value if isinstance(value, (int, np.integer)) else int(value)


def _check_psd(function: str, parameter: str, array: np.ndarray) -> None:
    fail = functools.partial(DomainError, function=function, parameter=parameter)
    if array.ndim != 2 or array.shape[0] != array.shape[1] or array.size == 0:
        raise fail(f"{parameter} must be a square matrix")
    scale = np.abs(array).max()
    if not np.allclose(array, array.T, rtol=TOLERANCES["symmetry_relative"], atol=1e-12 * scale):
        raise fail(f"{parameter} must be symmetric")
    if np.linalg.eigvalsh(array).min() < -TOLERANCES["psd_relative"] * scale:
        raise fail(f"{parameter} must be positive semi-definite")


def _check_moments(function: str, arguments: dict) -> None:
    skew, kurtosis = arguments.get("skew", 0.0), arguments.get("kurtosis", 3.0)
    if np.any(np.asarray(kurtosis, dtype=float) < np.asarray(skew, dtype=float) ** 2 + 1 - 1e-12):
        raise DomainError("impossible moments: raw kurtosis must be at least skew^2 + 1",
                          function=function, parameter="kurtosis")


def _check_result(function: str, value) -> None:
    if isinstance(value, dict):
        for item in value.values():
            _check_result(function, item)
        return
    if isinstance(value, (list, tuple)):
        for item in value:
            _check_result(function, item)
        return
    if isinstance(value, (float, np.floating)):
        bad = math.isnan(value) or (math.isinf(value) and function not in MAY_BE_INFINITE)
    elif isinstance(value, np.ndarray) and value.dtype.kind == "f":
        bad = bool(np.isnan(value).any()) or (function not in MAY_BE_INFINITE and bool(np.isinf(value).any()))
    else:
        return
    if bad:
        raise NumericalError(f"{function}: the result is not finite (overflow or an undefined operation)",
                             function=function)


def guard(fn):
    """Wrap one public function with the boundary checks."""
    name = fn.__name__
    signature = inspect.signature(fn)
    rules = constraints(name, signature.parameters)
    integers = (INTEGER_PARAMETERS | INTEGER_FOR.get(name, set())) & set(signature.parameters)
    matrices = PSD_PARAMETERS.get(name, set())
    variadic = {p.name for p in signature.parameters.values() if p.kind == p.VAR_POSITIONAL}

    @functools.wraps(fn)
    def checked(*args, **kwargs):
        bound = signature.bind(*args, **kwargs)  # TypeError for a wrong call, as before
        for parameter, value in bound.arguments.items():
            array = _check_value(name, parameter, list(value) if parameter in variadic else value)
            if array is None:
                continue
            if parameter in rules:
                _check_rule(name, parameter, array, rules[parameter])
            if parameter in integers:
                bound.arguments[parameter] = _as_integer(name, parameter, value)
            if parameter in matrices:
                _check_psd(name, parameter, array)
        if name in MOMENT_FUNCTIONS:
            _check_moments(name, bound.arguments)
        try:
            result = fn(*bound.args, **bound.kwargs)
        except RhysticError as exc:
            exc.function = name  # report the function the caller actually used
            raise
        except (np.linalg.LinAlgError, ArithmeticError) as exc:
            raise NumericalError(str(exc), function=name) from exc
        except ValueError as exc:
            raise DomainError(str(exc), function=name) from exc
        _check_result(name, result)
        if name in _WARN_MATRIX:
            warn_if_ill_conditioned(bound.arguments[_WARN_MATRIX[name]])
        return result

    checked.__rhystic_guarded__ = True
    return checked


def warn_if_ill_conditioned(matrix, name: str = "cov") -> None:
    eigenvalues = np.linalg.eigvalsh(np.asarray(matrix, dtype=float))
    if eigenvalues.min() > 0 and eigenvalues.max() / eigenvalues.min() > TOLERANCES["ill_conditioned"]:
        warnings.warn(f"{name} is ill-conditioned (condition number above 1e8): weights are very sensitive "
                      "to estimation error", NumericalWarning, stacklevel=3)


def install(divisions) -> None:
    """Guard every public function, in the division module and in its defining module."""
    import sys

    for division in divisions:
        for name in division.__all__:
            fn = getattr(division, name)
            if getattr(fn, "__rhystic_guarded__", False):
                continue
            wrapped = guard(fn)
            setattr(division, name, wrapped)
            setattr(sys.modules[fn.__module__], name, wrapped)
