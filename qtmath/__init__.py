"""Compatibility package. New code should use ``import rhystic_math as rm``."""


from . import level01_probability as probability
from . import level02_statistics as statistics
from . import level03_linear_algebra as linear_algebra
from . import level04_calculus_optimization as optimization
from . import level05_time_series as time_series
from . import level06_stochastic_calculus as stochastic
from . import level07_derivatives as derivatives
from . import level08_portfolio_risk as risk
from . import level09_microstructure as microstructure
from . import level10_research_ml as research

# The functions most trading systems reach for first.
from .level01_probability import bayes_posterior, poisson_pmf
from .level02_statistics import sharpe_t_stat, prob_at_least_one_false_win, ols_beta
from .level03_linear_algebra import portfolio_volatility, min_variance_weights, shrink_covariance
from .level04_calculus_optimization import mean_variance_weights, volatility_drag_growth
from .level05_time_series import log_returns, annualize_vol, half_life, garch_forecast
from .level06_stochastic_calculus import simulate_gbm, gamblers_ruin_win_probability
from .level07_derivatives import black_scholes_call, black_scholes_put, delta, gamma, vega, implied_vol
from .level08_portfolio_risk import (
    sharpe_ratio,
    annualize_sharpe,
    kelly_bet_fraction,
    parametric_var,
    parametric_es,
    max_drawdown,
)
from .level09_microstructure import spread_bps, book_imbalance, sqrt_impact, implementation_shortfall

kelly_fraction = kelly_bet_fraction
"""Alias of :func:`kelly_bet_fraction`: f* = (b*p - q) / b."""

__version__ = "1.4.0"
