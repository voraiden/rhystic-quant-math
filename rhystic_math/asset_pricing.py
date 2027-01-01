"""Division V: Asset Pricing.

Option pricing and factor models.
"""

from ._inherited.level07_derivatives import (
    d1_d2,
    black_scholes_call,
    black_scholes_put,
    put_from_call,
    call_from_put,
    parity_gap,
    delta,
    gamma,
    vega,
    theta,
    rho,
    implied_vol,
    gamma_pnl,
    breakeven_move,
)
from ._inherited.level04_calculus_optimization import (
    option_pnl_taylor,
)
from ._inherited.level08_portfolio_risk import (
    beta,
    capm_expected_return,
    alpha,
    ols_factor_loadings,
    fama_french_expected_excess,
)
from .native.pricing import (
    binomial_option_price,
    monte_carlo_option_price,
    digital_option_price,
)

NUMERAL = "V"
TITLE = "Asset Pricing"
__all__ = [
    "binomial_option_price",
    "monte_carlo_option_price",
    "digital_option_price",
    "d1_d2",
    "black_scholes_call",
    "black_scholes_put",
    "put_from_call",
    "call_from_put",
    "parity_gap",
    "delta",
    "gamma",
    "vega",
    "theta",
    "rho",
    "implied_vol",
    "gamma_pnl",
    "breakeven_move",
    "option_pnl_taylor",
    "beta",
    "capm_expected_return",
    "alpha",
    "ols_factor_loadings",
    "fama_french_expected_excess",
]
