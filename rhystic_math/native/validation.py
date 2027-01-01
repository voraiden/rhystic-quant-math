"""Multiple-testing corrections and time-series-aware resampling."""

from __future__ import annotations

from typing import Sequence

import numpy as np

from . import _validate as v


def _pvalues(p) -> np.ndarray:
    a = v.vector(p, "p_values")
    if np.any(a < 0) or np.any(a > 1):
        raise ValueError("p_values must be in [0, 1]")
    return a


def holm_adjust(p_values) -> list:
    """Holm step-down adjusted p-values: controls the family-wise error under any dependence.

    >>> [round(x, 3) for x in holm_adjust([0.01, 0.04, 0.03])]
    [0.03, 0.06, 0.06]
    """
    p = _pvalues(p_values)
    order = np.argsort(p)
    adj = np.maximum.accumulate((p.size - np.arange(p.size)) * p[order])
    out = np.empty(p.size)
    out[order] = np.minimum(adj, 1.0)
    return out.tolist()


def benjamini_hochberg(p_values) -> list:
    """Benjamini-Hochberg adjusted p-values: controls the false discovery rate.

    Valid for independent or positively dependent tests.

    >>> [round(x, 3) for x in benjamini_hochberg([0.01, 0.04, 0.03])]
    [0.03, 0.04, 0.04]
    """
    p = _pvalues(p_values)
    order = np.argsort(p)[::-1]
    ranks = np.arange(p.size, 0, -1)
    adj = np.minimum.accumulate(p.size / ranks * p[order])
    out = np.empty(p.size)
    out[order] = np.minimum(adj, 1.0)
    return out.tolist()


def purged_kfold_splits(n: int, n_splits: int = 5, purge: int = 0, embargo: int = 0) -> list:
    """K-fold splits of ordered data with contiguous test blocks, purging and an embargo.

    Removes `purge` training points before each test block and `embargo` points
    after it. Training data may come after the test block, so this measures
    model stability, not a tradable backtest.

    >>> [list(map(len, pair)) for pair in purged_kfold_splits(10, 5, 1, 1)]
    [[7, 2], [6, 2], [6, 2], [6, 2], [7, 2]]
    """
    n = v.integer(n, "n", 2, 10_000)
    k = v.integer(n_splits, "n_splits", 2, min(n, 50))
    purge, embargo = v.integer(purge, "purge", 0, n), v.integer(embargo, "embargo", 0, n)
    index = np.arange(n)
    splits = []
    for block in np.array_split(index, k):
        keep = (index < block[0] - purge) | (index > block[-1] + embargo)
        if not keep.any():
            raise ValueError("purge and embargo leave no training data")
        splits.append([index[keep].tolist(), block.tolist()])
    return splits


def stationary_bootstrap_indices(n: int, mean_block: float, seed: int = 0) -> list:
    """Indices for one stationary-bootstrap resample (Politis-Romano 1994).

    Blocks start uniformly at random, have geometric length with the given mean
    and wrap around the end of the series.

    >>> len(stationary_bootstrap_indices(50, 5, seed=1))
    50
    """
    n = v.integer(n, "n", 2, 100_000)
    mean_block = v.positive(mean_block, "mean_block")
    if mean_block < 1:
        raise ValueError("mean_block must be at least 1")
    rng = np.random.default_rng(seed)
    restart = rng.random(n) < 1.0 / mean_block
    restart[0] = True
    starts = rng.integers(0, n, n)
    block = np.cumsum(restart) - 1
    first = np.flatnonzero(restart)
    return ((starts[first][block] + np.arange(n) - first[block]) % n).tolist()


def point_in_time_split(decisions: Sequence[int], features_known: Sequence[int],
                        labels_known: Sequence[int], cutoff: int, stop: int,
                        gap: int = 0) -> dict[str, list[int]]:
    """Separate training and evaluation rows using information availability.

    Supply aligned integer ticks on one UTC clock, ordered by decision time.
    Repeated times keep cross sections together. Features must be available
    by their row decision. Training labels must arrive strictly before
    cutoff minus gap. Evaluation decisions are in [cutoff, stop). Their
    labels may arrive later and must be withheld until scoring. Other rows
    are excluded. Returns zero-based row indices. Raises on an empty side,
    invalid chronology or integers outside the exact JSON range.

    >>> point_in_time_split([1, 2, 3], [0, 1, 2], [2, 4, 5], 3, 4)
    {'train': [0], 'test': [2], 'excluded': [1]}
    """
    limit = 2**53 - 1

    def ticks(values: Sequence[int], name: str) -> np.ndarray:
        a = np.asarray(values)
        if (a.ndim != 1 or a.size == 0 or a.dtype.kind not in "iu"
                or np.any(a > limit) or (a.dtype.kind == "i" and np.any(a < -limit))
                or any(isinstance(x, (bool, np.bool_)) for x in values)):
            raise ValueError(f"{name} must contain exact integer ticks")
        return a.astype(np.int64, copy=False)

    d = ticks(decisions, "decisions")
    f = ticks(features_known, "features_known")
    y = ticks(labels_known, "labels_known")
    start, end, delay = ticks([cutoff, stop, gap], "window")
    if d.shape != f.shape or d.shape != y.shape:
        raise ValueError("timestamp series must have equal lengths")
    if np.any(d[1:] < d[:-1]) or np.any(f > d) or np.any(y < d):
        raise ValueError("unordered decisions, future features or premature labels")
    if end <= start or delay < 0:
        raise ValueError("need stop > cutoff and gap >= 0")
    train = y < start - delay
    test = (d >= start) & (d < end)
    if not train.any() or not test.any():
        raise ValueError("empty training or evaluation set")
    return {"train": np.flatnonzero(train).tolist(), "test": np.flatnonzero(test).tolist(),
            "excluded": np.flatnonzero(~(train | test)).tolist()}
