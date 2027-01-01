"""Probability forecasts and distribution shift."""

from __future__ import annotations

import numpy as np

from . import _validate as v


def brier_score(probabilities, outcomes) -> float:
    """Mean squared error of probability forecasts for 0/1 outcomes; 0 is perfect.

    >>> brier_score([1.0, 0.0], [1, 0])
    0.0
    """
    p, y = v.vector(probabilities, "probabilities"), v.vector(outcomes, "outcomes")
    if p.size != y.size or np.any(p < 0) or np.any(p > 1) or not np.isin(y, [0, 1]).all():
        raise ValueError("need probabilities in [0, 1] and 0/1 outcomes of equal length")
    return float(np.mean((p - y) ** 2))


def population_stability_index(expected, actual, bins: int = 10) -> float:
    """PSI = sum (a_i - e_i) ln(a_i / e_i) over quantile bins of the reference sample.

    A heuristic drift measure, not a test; its value depends on the binning.
    Raises if any bin is empty in either sample instead of substituting a small number.

    >>> population_stability_index(list(range(100)), list(range(100)))
    0.0
    """
    e, a = v.vector(expected, "expected", 2), v.vector(actual, "actual", 2)
    bins = v.integer(bins, "bins", 2, min(100, e.size))
    edges = np.unique(np.quantile(e, np.linspace(0, 1, bins + 1)))
    if edges.size < 3:
        raise ValueError("reference sample has too few distinct values")
    cuts = edges[1:-1]
    pe = np.bincount(np.searchsorted(cuts, e, side="right"), minlength=cuts.size + 1) / e.size
    pa = np.bincount(np.searchsorted(cuts, a, side="right"), minlength=cuts.size + 1) / a.size
    if np.any(pe == 0) or np.any(pa == 0):
        raise ValueError("a bin is empty: use fewer bins")
    return float(np.sum((pa - pe) * np.log(pa / pe)))
