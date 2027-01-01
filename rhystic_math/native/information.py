"""Information theory and a conjugate Bayesian update."""

from __future__ import annotations

import math

import numpy as np
from scipy import stats
from scipy.special import rel_entr, xlogy

from . import _validate as v


def _scale(base: float) -> float:
    if not (np.isfinite(base) and base > 1):
        raise ValueError("base must be greater than 1")
    return math.log(base)


def shannon_entropy(probs, base: float = 2.0) -> float:
    """Shannon entropy H = -sum p log p, in bits for base 2.

    >>> shannon_entropy([0.5, 0.5])
    1.0
    """
    p = v.distribution(probs, "probs")
    return float(-xlogy(p, p).sum() / _scale(base) + 0.0)


def kl_divergence(p, q, base: float = 2.0) -> float:
    """Relative entropy D(p || q) = sum p log(p / q). Infinite if q is 0 where p is not.

    >>> kl_divergence([0.5, 0.5], [0.5, 0.5])
    0.0
    """
    a, b = v.distribution(p, "p"), v.distribution(q, "q")
    if a.shape != b.shape:
        raise ValueError("p and q must have the same shape")
    return float(rel_entr(a, b).sum() / _scale(base))


def js_divergence(p, q, base: float = 2.0) -> float:
    """Jensen-Shannon divergence: mean KL divergence of p and q from their midpoint.

    Symmetric and finite; at most 1 bit for base 2.

    >>> js_divergence([1.0, 0.0], [0.0, 1.0])
    1.0
    """
    a, b = v.distribution(p, "p"), v.distribution(q, "q")
    if a.shape != b.shape:
        raise ValueError("p and q must have the same shape")
    # Per-bin rescaling avoids rounding the midpoint to zero. For almost
    # equal probabilities use the even series in t = (a-b)/(a+b).
    total = a + b
    mask = total > 0
    total = total[mask]
    t = (a[mask] - b[mask]) / total
    small = np.abs(t) < 0.01
    u = t[small] ** 2
    value = np.empty_like(t)
    value[small] = u * (1 + u * (1/6 + u * (1/15 + u/28)))
    x, y = a[mask][~small] / total[~small], b[mask][~small] / total[~small]
    value[~small] = 2 * (xlogy(x, 2*x) + xlogy(y, 2*y))
    # Accumulate below-ULP contributions before rounding the final sum.
    scaled = np.sum(np.ldexp(total, 512) * value)
    return math.ldexp(float(scaled) / (4 * _scale(base)), -512)


def conditional_entropy(joint, base: float = 2.0) -> float:
    """H(Y | X) for a joint table with X along rows and Y along columns.

    >>> conditional_entropy([[0.5, 0.0], [0.0, 0.5]])
    0.0
    """
    j = v.distribution(joint, "joint")
    if j.ndim != 2:
        raise ValueError("joint must be a 2-D table")
    px = j.sum(axis=1, keepdims=True)
    return float(-(xlogy(j, j) - xlogy(j, px)).sum() / _scale(base) + 0.0)


def mutual_information(joint, base: float = 2.0) -> float:
    """I(X; Y) = sum p(x,y) log[p(x,y) / (p(x) p(y))] for a joint probability table.

    Plug-in estimates from sample frequencies are biased upward in small samples.

    >>> mutual_information([[0.25, 0.25], [0.25, 0.25]])
    0.0
    """
    j = v.distribution(joint, "joint")
    if j.ndim != 2:
        raise ValueError("joint must be a 2-D table")
    rows, cols = j.sum(axis=1), j.sum(axis=0)
    with np.errstate(under="ignore"):
        product = np.outer(rows, cols)
    tiny = (j > 0) & (product < np.finfo(float).tiny)
    regular = rel_entr(j[~tiny], product[~tiny]).sum()
    # Log marginals separately only where the product lost precision.
    i, k = np.nonzero(tiny)
    p = j[i, k]
    rare = np.sum(p * (np.log(p) - np.log(rows[i]) - np.log(cols[k])))
    return float(max((regular + rare) / _scale(base), 0.0))


def beta_binomial_posterior(successes: int, trials: int, prior_a: float = 1.0, prior_b: float = 1.0,
                            confidence: float = 0.95) -> dict:
    """Posterior of a success probability: Beta(a + successes, b + failures).

    Assumes independent trials with one fixed probability. Returns the posterior
    parameters, mean and an equal-tailed credible interval. The default prior is uniform.

    >>> round(beta_binomial_posterior(7, 10)["mean"], 4)
    0.6667
    """
    n = v.integer(trials, "trials", 0)
    s = v.integer(successes, "successes", 0, n)
    a = v.positive(prior_a, "prior_a") + s
    b = v.positive(prior_b, "prior_b") + n - s
    tail = (1.0 - v.confidence(confidence)) / 2.0
    low, high = stats.beta.ppf([tail, 1.0 - tail], a, b)
    return {"a": a, "b": b, "mean": a / (a + b), "low": float(low), "high": float(high)}
