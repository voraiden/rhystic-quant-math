"""Historical tail risk and VaR backtests. Losses are reported as positive numbers."""

from __future__ import annotations

import math

import numpy as np
from scipy import stats
from scipy.special import xlogy

from . import _validate as v


def _tail_size(n: int, confidence: float) -> float:
    size = n * (1.0 - v.confidence(confidence))
    nearest = round(size)
    if abs(size - nearest) <= n * math.ulp(float(confidence)) / 2 + math.ulp(size):
        size = float(nearest)
    if size < 1.0:
        raise ValueError("need at least one expected tail observation at this confidence")
    return size


def historical_var(returns, confidence: float = 0.95) -> float:
    """Historical value at risk: minus the empirical (1 - confidence) quantile (linear interpolation).

    Refuses samples with less than one expected observation in the tail.

    >>> round(historical_var([-0.05, -0.02] + [0.01] * 18, 0.95), 4)
    0.0215
    """
    r = v.vector(returns, "returns", 2)
    _tail_size(r.size, confidence)
    position = (r.size - 1) * (1.0 - confidence)
    lo = math.floor(position)
    hi = min(lo + 1, r.size - 1)
    values = np.partition(r, [lo, hi])
    a, b, fraction = float(values[lo]), float(values[hi]), position - lo
    # Opposite endpoints can have a difference larger than float64.
    if a < 0 < b:
        return -((1 - fraction)*a + fraction*b)
    return -(a + fraction*(b-a))


def historical_expected_shortfall(returns, confidence: float = 0.95) -> float:
    """Average loss over exactly the worst (1 - confidence) fraction of observations.

    The boundary observation gets fractional weight (Acerbi-Tasche), which keeps
    the estimator coherent for admissible samples. Requires at least one
    expected observation in the tail.

    >>> round(historical_expected_shortfall([-0.05, -0.02] + [0.01] * 18, 0.95), 4)
    0.05
    """
    r = v.vector(returns, "returns", 2)
    size = _tail_size(r.size, confidence)
    whole = math.floor(size)
    ordered = np.partition(r, min(whole, r.size-1))
    tail = ordered[:math.ceil(size)]
    scale = float(np.abs(tail).max())
    if scale == 0:
        return 0.0
    normalized = tail / scale
    total = float(normalized[:whole].sum())
    if size > whole:
        total += (size - whole) * normalized[-1]
    return float(-(total / size) * scale)


def _deviance(observed: int, expected: float) -> float:
    """Poisson deviance contribution before the factor two."""
    if not observed:
        return expected
    delta = (observed - expected) / expected
    if abs(delta) < 0.01:
        # (1+d)log(1+d)-d, with the linear terms cancelled analytically.
        return expected * delta**2 * math.fsum(
            (-delta)**k / ((k+1)*(k+2)) for k in range(9))
    return observed * (math.log(observed) - math.log(expected)) - (observed - expected)


def kupiec_test(exceptions: int, n_obs: int, confidence: float = 0.95) -> dict:
    """Kupiec proportion-of-failures test of VaR coverage (likelihood ratio, chi-squared 1).

    Null: the exception probability is 1 - confidence. Low power in short samples.

    >>> round(kupiec_test(5, 100, 0.95)["stat"], 6)
    0.0
    """
    n = v.integer(n_obs, "n_obs", 1)
    x = v.integer(exceptions, "exceptions", 0, n)
    p, hat = 1.0 - v.confidence(confidence), x / n
    stat = 2.0 * (_deviance(x, n*p) + _deviance(n-x, n*confidence))
    stat = max(stat, 0.0)
    return {"stat": stat, "p_value": float(stats.chi2.sf(stat, 1)), "observed_rate": hat, "expected_rate": p}


def christoffersen_test(hits) -> dict:
    """Christoffersen independence test: do VaR exceptions cluster? (LR, chi-squared 1.)

    Args:
        hits: 0/1 series, 1 where the loss exceeded VaR.

    >>> christoffersen_test([0] * 45 + [1] * 5 + [0] * 50)["p_value"] < 0.001
    True
    """
    h = v.vector(hits, "hits", 2)
    if not np.isin(h, [0, 1]).all():
        raise ValueError("hits must be 0 or 1")
    a, b = h[:-1].astype(int), h[1:].astype(int)
    n = np.array([[np.sum((a == i) & (b == j)) for j in (0, 1)] for i in (0, 1)], dtype=float)
    if n.sum(axis=1).min() == 0:
        raise ValueError("test is undefined: the series needs both states before the last observation")
    pi01, pi11 = n[0, 1] / n[0].sum(), n[1, 1] / n[1].sum()
    pi = n[:, 1].sum() / n.sum()
    restricted = xlogy(n[:, 0].sum(), 1 - pi) + xlogy(n[:, 1].sum(), pi)
    free = xlogy(n[0, 0], 1 - pi01) + xlogy(n[0, 1], pi01) + xlogy(n[1, 0], 1 - pi11) + xlogy(n[1, 1], pi11)
    stat = max(2.0 * float(free - restricted), 0.0)
    return {"stat": stat, "p_value": float(stats.chi2.sf(stat, 1)), "p_after_calm": float(pi01), "p_after_hit": float(pi11)}
