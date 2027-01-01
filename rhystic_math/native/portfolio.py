"""Risk decomposition, risk parity and concentration."""

from __future__ import annotations

import math

import numpy as np

from . import _validate as v


def _relative_weights(weights) -> np.ndarray:
    w = v.vector(weights, "weights")
    scale = float(np.max(np.abs(w)))
    if scale == 0:
        raise ValueError("weights are all zero, portfolio variance is zero")
    return w / scale


def risk_contributions(weights, cov) -> list:
    """Each asset's share of portfolio variance, w_i (Cov w)_i / (w' Cov w). Shares sum to 1.

    >>> [round(x, 2) for x in risk_contributions([0.5, 0.5], [[0.04, 0], [0, 0.01]])]
    [0.8, 0.2]
    """
    w = _relative_weights(weights)
    c = v.relative_covariance(cov, w.size)
    marginal = c @ w
    total = float(w @ marginal)
    if total <= 0:
        raise ValueError("portfolio variance is zero")
    return (w * marginal / total).tolist()


def risk_parity_weights(cov, tol: float = 1e-10, max_iter: int = 10_000) -> list:
    """Long-only, fully invested weights with equal risk contributions.

    Cyclical coordinate descent on the convex problem 0.5 x'Cx - (1/N) sum ln x_i,
    then normalised. Raises if it does not converge.

    >>> [round(x, 4) for x in risk_parity_weights([[0.04, 0], [0, 0.01]])]
    [0.3333, 0.6667]
    """
    c = v.relative_covariance(cov)
    n = c.shape[0]
    if n > 500:
        raise ValueError("at most 500 assets")
    tol = v.positive(tol, "tol")
    budget = 1.0 / n
    # scale so that the tolerance does not depend on the units of cov
    c = c / np.mean(np.diag(c))
    x = 1.0 / np.sqrt(np.diag(c))
    for _ in range(v.integer(max_iter, "max_iter", 1, 100_000)):
        for i in range(n):
            off = c[i] @ x - c[i, i] * x[i]
            root = math.hypot(off, 2 * math.sqrt(c[i, i] * budget))
            # Rationalize the positive root when subtraction loses digits.
            x[i] = (2 * budget / (root + off) if off >= 0
                    else (root - off) / (2 * c[i, i]))
        if np.max(np.abs(x * (c @ x) - budget)) < tol:
            return (x / x.sum()).tolist()
    raise ValueError("risk parity did not converge; check the conditioning of cov")


def effective_number_of_assets(weights) -> float:
    """Inverse Herfindahl index of gross weights: 1 / sum(s_i^2), s_i = |w_i| / sum|w|.

    >>> effective_number_of_assets([0.25, 0.25, 0.25, 0.25])
    4.0
    """
    w = np.abs(_relative_weights(weights))
    s = w / w.sum()
    return float(1.0 / np.sum(s * s))


def diversification_ratio(weights, cov) -> float:
    """Weighted average volatility divided by portfolio volatility (Choueifaty). Long-only.

    >>> round(diversification_ratio([0.5, 0.5], [[0.04, 0], [0, 0.04]]), 4)
    1.4142
    """
    w = _relative_weights(weights)
    if np.any(w < 0):
        raise ValueError("weights must be non-negative and not all zero")
    c = v.relative_covariance(cov, w.size)
    return float(w @ np.sqrt(np.diag(c)) / math.sqrt(w @ c @ w))
