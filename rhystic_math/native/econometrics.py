"""Autocorrelation-robust errors and tests of serial dependence."""

from __future__ import annotations

import math

import numpy as np
from scipy import stats

from . import _validate as v


def newey_west_se(X, y, lags: int, add_intercept: bool = True) -> dict:
    """OLS with Newey-West (Bartlett kernel) heteroskedasticity and autocorrelation robust errors.

    Args:
        X: (n,) or (n, k) regressors.
        y: (n,) target.
        lags: kernel bandwidth; 0 gives White's heteroskedasticity-robust errors.
    Returns coefficients and standard errors (no small-sample correction).

    >>> round(newey_west_se([1, 2, 3, 4, 5], [1, 2, 3, 4, 6], 1)["coef"][1], 2)
    1.2
    """
    yy = v.vector(y, "y", 3)
    A = np.asarray(X, dtype=float)
    A = A[:, None] if A.ndim == 1 else A
    if A.ndim != 2 or A.shape[0] != yy.size or not np.all(np.isfinite(A)):
        raise ValueError("X must be finite with one row per observation")
    if add_intercept:
        A = np.column_stack([np.ones(yy.size), A])
    lags = v.integer(lags, "lags", 0, yy.size - 1)
    if yy.size <= A.shape[1] or np.linalg.matrix_rank(A) < A.shape[1]:
        raise ValueError("need more observations than parameters and full column rank")
    Q, R = np.linalg.qr(A)
    coef = np.linalg.solve(R, Q.T @ yy)
    u = A * (yy - A @ coef)[:, None]
    meat = u.T @ u
    for k in range(1, lags + 1):
        gamma = u[k:].T @ u[:-k]
        meat += (1.0 - k / (lags + 1.0)) * (gamma + gamma.T)
    R_inv = np.linalg.inv(R)
    bread = R_inv @ R_inv.T
    cov = bread @ meat @ bread
    return {"coef": coef.tolist(), "se": np.sqrt(np.maximum(np.diag(cov), 0.0)).tolist()}


def ljung_box(x, lags: int = 10) -> dict:
    """Ljung-Box Q = n(n+2) sum rho_k^2/(n-k), chi-squared with `lags` degrees of freedom.

    Null: no autocorrelation up to `lags`. For residuals of a fitted model the
    degrees of freedom would need reducing; this function does not do that.

    >>> ljung_box([1, -1] * 20, 1)["p_value"] < 0.001
    True
    """
    a = v.vector(x, "x", 3)
    lags = v.integer(lags, "lags", 1, a.size - 1)
    if np.ptp(a) == 0:
        raise ValueError("series has zero variance")
    d = a - a.mean()
    rho = np.array([d[k:] @ d[:-k] for k in range(1, lags + 1)]) / (d @ d)
    q = float(a.size * (a.size + 2) * np.sum(rho ** 2 / (a.size - np.arange(1, lags + 1))))
    return {"stat": q, "p_value": float(stats.chi2.sf(q, lags))}


def variance_ratio(returns, q: int = 2) -> dict:
    """Lo-MacKinlay variance ratio VR(q) = Var(q-period return) / (q Var(1-period return)).

    VR = 1 under a random walk; above 1 suggests momentum, below 1 mean reversion.
    Uses overlapping returns with the unbiased corrections; z assumes iid
    (homoskedastic) increments and is not valid under volatility clustering.

    >>> variance_ratio([1, -1] * 50, 2)["ratio"] < 0.1
    True
    """
    r = v.vector(returns, "returns", 4)
    q = v.integer(q, "q", 2, r.size // 2)
    if np.ptp(r) == 0:
        raise ValueError("returns have zero variance")
    n, mu = r.size, r.mean()
    var1 = np.sum((r - mu) ** 2) / (n - 1)
    sums = np.convolve(r, np.ones(q), mode="valid")
    m = q * (n - q + 1) * (1.0 - q / n)
    ratio = float(np.sum((sums - q * mu) ** 2) / m / var1)
    phi = 2.0 * (2 * q - 1) * (q - 1) / (3.0 * q * n)
    z = (ratio - 1.0) / math.sqrt(phi)
    return {"ratio": ratio, "z": z, "p_value": float(2 * stats.norm.sf(abs(z)))}
