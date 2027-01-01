"""Rhystic Math: a quantitative finance research library.

    import rhystic_math as rm
    rm.black_scholes_call(S=100, K=100, r=0.05, sigma=0.2, T=1)   # 10.45
    rm.risk_analytics.max_drawdown

Functions are available at the top level and in ten division modules.
"""

from . import (
    foundations,
    mathematical_methods,
    financial_econometrics,
    stochastic_systems,
    asset_pricing,
    portfolio_science,
    risk_analytics,
    market_dynamics,
    computational_intelligence,
    research_methodology,
)
DIVISIONS = (
    foundations,
    mathematical_methods,
    financial_econometrics,
    stochastic_systems,
    asset_pricing,
    portfolio_science,
    risk_analytics,
    market_dynamics,
    computational_intelligence,
    research_methodology,
)
from . import boundary, errors

# Every legacy division function gets the same input and result checks, on every import path.
boundary.install(DIVISIONS)

from .foundations import *  # noqa: F401,F403
from .mathematical_methods import *  # noqa: F401,F403
from .financial_econometrics import *  # noqa: F401,F403
from .stochastic_systems import *  # noqa: F401,F403
from .asset_pricing import *  # noqa: F401,F403
from .portfolio_science import *  # noqa: F401,F403
from .risk_analytics import *  # noqa: F401,F403
from .market_dynamics import *  # noqa: F401,F403
from .computational_intelligence import *  # noqa: F401,F403
from .research_methodology import *  # noqa: F401,F403

kelly_fraction = kelly_bet_fraction  # noqa: F405
"""Alias of :func:`kelly_bet_fraction`."""

__version__ = "1.4.0"

# Structured results and instrument identifiers require dedicated domain checks.
# Versioned divisions are opt-in and never auto-registered as tools.
from . import derivatives
VERSIONED_DIVISIONS = (derivatives,)
