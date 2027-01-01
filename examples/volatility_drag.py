"""The same average return compounds differently at different volatilities.

Compares the approximation g = mu - sigma^2 / 2 with the exact growth of an
alternating +mu+sigma, mu-sigma return sequence.
Run: python examples/volatility_drag.py
"""

import math

import rhystic_math as rm


def run(mu=0.10, sigma=0.20):
    exact = 0.5 * (math.log1p(mu + sigma) + math.log1p(mu - sigma))
    return {"approximation": rm.volatility_drag_growth(mu, sigma), "exact_log_growth": exact}


if __name__ == "__main__":
    for sigma in (0.05, 0.20, 0.40):
        out = run(sigma=sigma)
        print(f"sigma={sigma:.2f}  approx={out['approximation']:+.4f}  exact={out['exact_log_growth']:+.4f}")
