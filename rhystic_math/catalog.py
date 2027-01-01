"""Twelve research divisions over the stable v1 import paths.

A name has exactly one primary division. Values resolve to the guarded Python
objects. Only transports decide which subset accepts JSON input.
"""
from types import MappingProxyType
from . import DIVISIONS

_TITLES = (
    "Numerical Mathematics", "Probability and Statistical Inference",
    "Financial Time Series and Econometrics", "Stochastic Processes and Simulation",
    "Quantitative Signal Research", "Factor Models and Covariance Estimation",
    "Portfolio Construction and Optimization", "Risk Mathematics",
    "Derivatives and Financial Engineering", "Market Microstructure and Execution Mathematics",
    "Statistical Learning and Financial ML", "Research Validation and Performance Analysis",
)
_DEFAULTS = dict(foundations=2, mathematical_methods=1, financial_econometrics=3,
                 stochastic_systems=4, asset_pricing=9, portfolio_science=7,
                 risk_analytics=8, market_dynamics=10, computational_intelligence=11,
                 research_methodology=12)
_SPECIAL = {
    2: "holm_adjust benjamini_hochberg stationary_bootstrap_indices",
    3: "realized_volatility parkinson_volatility garman_klass_volatility rogers_satchell_volatility hmm_filter fit_gaussian_hmm",
    4: "stationary_distribution expected_duration",
    5: "rank_ic lag_signal hedge_ratio spread",
    6: ("covariance_matrix covariance_from_vols_corr pca_explained_variance pca_components "
        "beta capm_expected_return alpha ols_factor_loadings fama_french_expected_excess "
        "scaled_identity_target constant_correlation_target shrink_covariance "
        "ledoit_wolf_intensity ledoit_wolf_covariance"),
    8: ("risk_contributions effective_number_of_assets diversification_ratio portfolio_variance "
        "portfolio_volatility two_asset_volatility kelly_bet_fraction kelly_continuous"),
    12: "sharpe_ratio annualize_sharpe round_trip_return volatility_drag_growth",
}
_INDEX = {name: number for number, names in _SPECIAL.items() for name in names.split()}


def _build():
    groups = {title: {} for title in _TITLES}
    for module in DIVISIONS:
        default = _DEFAULTS[module.__name__.split(".")[-1]]
        for name in module.__all__:
            title = _TITLES[_INDEX.get(name, default) - 1]
            groups[title][name] = getattr(module, name)
    return MappingProxyType({title: MappingProxyType(items) for title, items in groups.items()})


RESEARCH_DIVISIONS = _build()
