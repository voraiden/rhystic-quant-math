"""Lattice, Monte Carlo and digital option pricing under Black-Scholes assumptions."""

from __future__ import annotations

import math

import numpy as np
from scipy import stats

from . import _validate as v


def _inputs(S, K, r, sigma, T, q, kind):
    S, K = v.positive(S, "S"), v.positive(K, "K")
    sigma, T = v.positive(sigma, "sigma"), v.positive(T, "T")
    if not (np.isfinite(r) and np.isfinite(q)):
        raise ValueError("r and q must be finite")
    if kind not in ("call", "put"):
        raise ValueError("kind must be 'call' or 'put'")
    return S, K, float(r), sigma, T, float(q), 1.0 if kind == "call" else -1.0


def binomial_option_price(S, K, r, sigma, T, steps: int = 500, kind: str = "call",
                          american: bool = False, q: float = 0.0) -> float:
    """Cox-Ross-Rubinstein binomial tree price, European or American.

    u = exp(sigma sqrt(dt)), d = 1/u, p = (exp((r-q) dt) - d) / (u - d).
    The European value converges to Black-Scholes with error of order 1/steps,
    oscillating with the parity of steps.

    >>> round(binomial_option_price(100, 100, 0.05, 0.2, 1, 2000), 2)
    10.45
    """
    S, K, r, sigma, T, q, sign = _inputs(S, K, r, sigma, T, q, kind)
    n = v.integer(steps, "steps", 1, 10_000)
    dt = T / n
    log_u = sigma * math.sqrt(dt)
    up, down = math.exp(log_u), math.exp(-log_u)
    p = (math.exp((r - q) * dt) - down) / (up - down)
    if not 0.0 < p < 1.0:
        raise ValueError("no risk-neutral probability: use more steps (sigma sqrt(dt) must exceed |r - q| dt)")
    disc = math.exp(-r * dt)
    j = np.arange(n + 1)
    value = np.maximum(sign * (S * np.exp(log_u * (2 * j - n)) - K), 0.0)
    for level in range(n - 1, -1, -1):
        value = disc * (p * value[1:] + (1.0 - p) * value[:-1])
        if american:
            nodes = S * np.exp(log_u * (2 * j[: level + 1] - level))
            value = np.maximum(value, sign * (nodes - K))
    return float(value[0])


def monte_carlo_option_price(S, K, r, sigma, T, n_paths: int = 100_000, seed: int = 0, kind: str = "call",
                             antithetic: bool = True, q: float = 0.0) -> dict:
    """European price by exact simulation of the terminal price, with its standard error.

    With antithetic=True, n_paths is rounded down to pairs and the standard error
    is computed on pair averages (the independent units).

    >>> out = monte_carlo_option_price(100, 100, 0.05, 0.2, 1, 200_000, seed=1)
    >>> abs(out["price"] - 10.4506) < 4 * out["std_error"]
    True
    """
    S, K, r, sigma, T, q, sign = _inputs(S, K, r, sigma, T, q, kind)
    n = v.integer(n_paths, "n_paths", 4, 1_000_000)
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(n // 2 if antithetic else n)
    drift, vol = (r - q - 0.5 * sigma**2) * T, sigma * math.sqrt(T)

    def payoff(shock):
        return np.maximum(sign * (S * np.exp(drift + vol * shock) - K), 0.0)

    samples = math.exp(-r * T) * (0.5 * (payoff(z) + payoff(-z)) if antithetic else payoff(z))
    return {"price": float(samples.mean()), "std_error": float(samples.std(ddof=1) / math.sqrt(samples.size))}


def digital_option_price(S, K, r, sigma, T, kind: str = "call", q: float = 0.0, payout: float = 1.0) -> float:
    """Cash-or-nothing European option: payout * exp(-rT) N(±d2).

    >>> round(digital_option_price(100, 100, 0.05, 0.2, 1), 4)
    0.5323
    """
    S, K, r, sigma, T, q, sign = _inputs(S, K, r, sigma, T, q, kind)
    d2 = (math.log(S / K) + (r - q - 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))
    return float(v.positive(payout, "payout") * math.exp(-r * T) * stats.norm.cdf(sign * d2))
