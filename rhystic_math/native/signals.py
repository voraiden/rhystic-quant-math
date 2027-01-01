"""Cross-sectional signal diagnostics on equally spaced observations."""
from __future__ import annotations

from typing import Sequence
import numpy as np
from scipy.stats import rankdata

from .._inherited.level05_time_series import _log_change
from ._validate import integer
from .econometrics import newey_west_se


def rank_ic(scores: Sequence[Sequence[float]], prices: Sequence[Sequence[float]],
            horizon: int, lags: int, delay: int = 1) -> dict:
    """Cross-sectional Spearman IC against subsequent holding-period returns.

    Rows are equally spaced times and columns are the same assets throughout.
    Score t must be known at t. Entry occurs at t+delay and exit at
    t+delay+horizon, with both intervals strictly positive. Supply only
    evaluation scores and exactly delay+horizon additional price rows.
    Uses average ranks for ties. Returns one IC per score row, its mean
    and Bartlett HAC standard error without a finite-sample correction.
    Require at least three dates and three assets, nonconstant cross sections,
    and lags from horizon-1 to number of scores minus one. Rejects missing
    observations. The caller must establish a point-in-time universe.

    >>> x = [[1, 2, 3], [3, 2, 1], [1, 3, 2]]
    >>> p = [[1, 1, 1], [1, 1, 1], [1, 2, 3], [1, 4, 9], [1, 8, 27]]
    >>> round(rank_ic(x, p, 1, 0)["mean_ic"], 6)
    0.166667
    """
    s, p = np.asarray(scores, dtype=float), np.asarray(prices, dtype=float)
    if s.ndim != 2 or min(s.shape) < 3 or not np.isfinite(s).all():
        raise ValueError("need finite scores for at least three dates and three assets")
    n, assets = s.shape
    h = integer(horizon, "horizon")
    wait = integer(delay, "delay")
    bandwidth = integer(lags, "lags", h-1, n-1)
    if p.shape != (n+wait+h, assets) or not np.isfinite(p).all() or np.any(p <= 0):
        raise ValueError("prices must be aligned, finite, positive and include the exit window")
    # Log returns preserve rank and avoid overflow of large price ratios.
    forward = _log_change(p[wait:wait+n], p[wait+h:])

    def unit_ranks(values):
        ranks = rankdata(values, axis=1, method="average") - (assets+1)/2
        lengths = np.linalg.norm(ranks, axis=1)
        if np.any(lengths == 0):
            raise ValueError("constant cross section has undefined rank correlation")
        return ranks / lengths[:, None]

    series = np.clip(np.sum(unit_ranks(s)*unit_ranks(forward), axis=1), -1., 1.)
    hac = newey_west_se(np.ones(n), series, bandwidth, add_intercept=False)
    return {"ic": series.tolist(), "mean_ic": float(series.mean()), "hac_se": hac["se"][0]}
