"""Strict input checks. Nothing here clips, renormalises or coerces a bad value."""

from __future__ import annotations

import numpy as np


def vector(x, name: str, minimum: int = 1) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if a.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    if a.size < minimum:
        raise ValueError(f"{name} needs at least {minimum} values")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} must be finite")
    return a


def distribution(x, name: str) -> np.ndarray:
    """Probabilities of any shape: non-negative and summing to 1."""
    a = np.asarray(x, dtype=float)
    if a.size == 0 or not np.all(np.isfinite(a)) or np.any(a < 0):
        raise ValueError(f"{name} must contain finite non-negative probabilities")
    if abs(a.sum() - 1.0) > 1e-8:
        raise ValueError(f"{name} must sum to 1, got {a.sum():.10g}")
    return a


def relative_covariance(c, size: int | None = None) -> np.ndarray:
    a = np.asarray(c, dtype=float)
    if a.ndim != 2 or a.shape[0] != a.shape[1] or a.size == 0 or not np.all(np.isfinite(a)):
        raise ValueError("cov must be a finite square matrix")
    if size is not None and a.shape[0] != size:
        raise ValueError("cov size does not match the weights")
    # Only for degree-zero statistics. Preserve the original physical units elsewhere.
    scale = np.max(np.abs(a))
    if scale == 0:
        raise ValueError("cov must be positive definite")
    a = a / scale
    if not np.allclose(a, a.T, rtol=1e-8, atol=1e-12 * np.abs(a).max()):
        raise ValueError("cov must be symmetric")
    if np.linalg.eigvalsh(a).min() <= 1e-12 * np.abs(a).max():
        raise ValueError("cov must be positive definite")
    return a


def positive(value, name: str) -> float:
    v = float(value)
    if not (np.isfinite(v) and v > 0):
        raise ValueError(f"{name} must be positive")
    return v


def integer(value, name: str, minimum: int = 1, maximum: int | None = None) -> int:
    if value != value or int(value) != value or value < minimum or (maximum is not None and value > maximum):
        top = "" if maximum is None else f" and at most {maximum}"
        raise ValueError(f"{name} must be an integer of at least {minimum}{top}")
    return int(value)


def confidence(value) -> float:
    v = float(value)
    if not 0.0 < v < 1.0:
        raise ValueError("confidence must be in (0, 1)")
    return v
