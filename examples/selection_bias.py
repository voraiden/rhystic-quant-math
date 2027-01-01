"""How good does the best of many worthless strategies look?

Every series is pure noise with zero true mean, so any "edge" is selection bias.
Run: python examples/selection_bias.py
"""

import numpy as np

import rhystic_math as rm

TRIALS, DAYS = 100, 504


def run(seed=2026):
    returns = np.random.default_rng(seed).normal(0.0, 0.01, size=(TRIALS, DAYS))
    sharpes = returns.mean(axis=1) / returns.std(axis=1, ddof=1)
    best = float(sharpes.max())
    return {
        "best_annual_sharpe": rm.annualize_sharpe(best),
        "naive_t_stat": rm.sharpe_t_stat(best, DAYS),
        "chance_of_a_false_win": rm.prob_at_least_one_false_win(TRIALS),
    }


if __name__ == "__main__":
    for key, value in run().items():
        print(f"{key:24s} {value:.3f}")
