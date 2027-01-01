"""Division IV: Stochastic Systems.

Random walks, Brownian motion and Ito calculus.
"""

from ._inherited.level06_stochastic_calculus import (
    random_walk_variance,
    random_walk_typical_distance,
    simulate_random_walk,
    brownian_increments,
    simulate_brownian_motion,
    quadratic_variation,
    gbm_terminal_price,
    gbm_expected_price,
    simulate_gbm,
    gbm_log_drift,
    volatility_drag,
    ito_drift,
    ito_diffusion,
    ito_log_drift,
    gamblers_ruin_win_probability,
    gamblers_ruin_unfair,
    simulate_gamblers_ruin,
    doubling_strategy_ruin_probability,
)

NUMERAL = "IV"
TITLE = "Stochastic Systems"
__all__ = [
    "random_walk_variance",
    "random_walk_typical_distance",
    "simulate_random_walk",
    "brownian_increments",
    "simulate_brownian_motion",
    "quadratic_variation",
    "gbm_terminal_price",
    "gbm_expected_price",
    "simulate_gbm",
    "gbm_log_drift",
    "volatility_drag",
    "ito_drift",
    "ito_diffusion",
    "ito_log_drift",
    "gamblers_ruin_win_probability",
    "gamblers_ruin_unfair",
    "simulate_gamblers_ruin",
    "doubling_strategy_ruin_probability",
]
