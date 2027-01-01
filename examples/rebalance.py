"""Synthetic cost sensitivity under fixed forecasts. No market performance."""
from rhystic_math import constrained_rebalance


def compare_costs() -> list[dict]:
    """Hold every input except proportional cost fixed across four allocations."""
    return [constrained_rebalance(
        mu=[.10, 0.], cov=[[.10, 0.], [0., .10]], current=[.5, .5],
        caps=[.8, .8], costs=[fee, fee], turnover_limit=.2, risk_aversion=1.,
    ) for fee in [0., .01, .04, .06]]


if __name__ == "__main__":
    for result in compare_costs():
        print(result)
