"""Division VII: Risk Analytics.

Value at risk, expected shortfall and drawdown.
"""

from ._inherited.level08_portfolio_risk import (
    parametric_var,
    parametric_es,
    max_drawdown,
)
from .native.risk import (
    historical_var,
    historical_expected_shortfall,
    kupiec_test,
    christoffersen_test,
)

NUMERAL = "VII"
TITLE = "Risk Analytics"
__all__ = [
    "historical_var",
    "historical_expected_shortfall",
    "kupiec_test",
    "christoffersen_test",
    "parametric_var",
    "parametric_es",
    "max_drawdown",
]
