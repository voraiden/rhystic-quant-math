"""Historical tail risk and VaR backtests. Losses are reported as positive numbers."""

from __future__ import annotations

import math

import numpy as np
from scipy import stats
from scipy.special import xlogy

from . import _validate as v


def _tail_size(n: int, confidence: float) -> float:
    size = n * (1.0 - v.confidence(confidence))
    if size < 1.0 - 1e-9:
        raise ValueError(f"need at least {math.ceil(1 / (1 - confidence))} observations for this confidence")
    return size


def historical_var(returns, confidence: float = 0.95) -> float:
    """Historical value at risk: minus the empirical (1 - confidence) quantile (linear interpolation).

    Refuses samples with less than one expected observation in the tail.

    >>> round(historical_var([-0.05, -0.02] + [0.01] * 18, 0.95), 4)
    0.0215
    """
    r = v.vector(returns, "returns", 2)
    _tail_size(r.size, confidence)
    return float(-np.quantile(r, 1.0 - confidence))


def historical_expected_shortfall(returns, confidence: float = 0.95) -> float:
    """Average loss over exactly the worst (1 - confidence) fraction of observations.

    The boundary observation gets fractional weight (Acerbi-Tasche), which keeps
    the estimator coherent for any sample size.

    >>> round(historical_expected_shortfall([-0.05, -0.02] + [0.01] * 18, 0.95), 4)
    0.05
    """
    r = np.sort(v.vector(returns, "returns", 2))
    size = _tail_size(r.size, confidence)
    whole = int(math.floor(size + 1e-9))
    total = r[:whole].sum() + max(size - whole, 0.0) * r[min(whole, r.size - 1)]
    return float(-total / size)


def kupiec_test(exceptions: int, n_obs: int, confidence: float = 0.95) -> dict:
    """Kupiec proportion-of-failures test of VaR coverage (likelihood ratio, chi-squared 1).

    Null: the exception probability is 1 - confidence. Low power in short samples.

    >>> round(kupiec_test(5, 100, 0.95)["stat"], 6)
    0.0
    """
    n = v.integer(n_obs, "n_obs", 1)
    x = v.integer(exceptions, "exceptions", 0, n)
    p, hat = 1.0 - v.confidence(confidence), x / n
    stat = 2.0 * float(xlogy(x, hat) + xlogy(n - x, 1 - hat) - xlogy(x, p) - xlogy(n - x, 1 - p))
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
