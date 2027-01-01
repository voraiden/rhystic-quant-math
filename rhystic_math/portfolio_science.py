"""Division VI: Portfolio Science.

Allocation, covariance estimation and position sizing.
"""

from ._inherited.level03_linear_algebra import (
    portfolio_variance,
    portfolio_volatility,
    two_asset_volatility,
    min_variance_weights,
    scaled_identity_target,
    constant_correlation_target,
    shrink_covariance,
    ledoit_wolf_intensity,
    ledoit_wolf_covariance,
)
from ._inherited.level04_calculus_optimization import (
    mean_variance_weights,
    mean_variance_weights_budget,
    volatility_drag_growth,
    round_trip_return,
)
from ._inherited.level08_portfolio_risk import (
    sharpe_ratio,
    annualize_sharpe,
    kelly_bet_fraction,
    kelly_continuous,
)
from .native.rebalance import constrained_rebalance
from .native.portfolio import (
    risk_contributions,
    risk_parity_weights,
    effective_number_of_assets,
    diversification_ratio,
)

NUMERAL = "VI"
TITLE = "Portfolio Science"
__all__ = [
    "constrained_rebalance",
    "risk_contributions",
    "risk_parity_weights",
    "effective_number_of_assets",
    "diversification_ratio",
    "portfolio_variance",
    "portfolio_volatility",
    "two_asset_volatility",
    "min_variance_weights",
    "scaled_identity_target",
    "constant_correlation_target",
    "shrink_covariance",
    "ledoit_wolf_intensity",
    "ledoit_wolf_covariance",
    "mean_variance_weights",
    "mean_variance_weights_budget",
    "volatility_drag_growth",
    "round_trip_return",
    "sharpe_ratio",
    "annualize_sharpe",
    "kelly_bet_fraction",
    "kelly_continuous",
]
