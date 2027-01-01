"""Division X: Research Methodology.

Multiple testing, backtest hygiene and strategy checks.
"""

from ._inherited.level02_statistics import (
    sharpe_t_stat,
    sharpe_t_stat_autocorr,
    sharpe_p_value,
    periods_for_t_stat,
    prob_at_least_one_false_win,
    bonferroni_alpha,
    tests_for_false_win_prob,
    expected_false_wins,
)
from ._inherited.level10_research_ml import (
    lag_signal,
    strategy_returns,
    survivorship_bias,
    walk_forward_splits,
    expected_max_sharpe,
    probabilistic_sharpe_ratio,
    deflated_sharpe_ratio,
)
from ._inherited.check import (
    min_track_record_length,
    check_strategy,
)
from .native.signals import rank_ic
from .native.validation import (
    point_in_time_split,
    holm_adjust,
    benjamini_hochberg,
    purged_kfold_splits,
    stationary_bootstrap_indices,
)

NUMERAL = "X"
TITLE = "Research Methodology"
__all__ = [
    "rank_ic",
    "point_in_time_split",
    "holm_adjust",
    "benjamini_hochberg",
    "purged_kfold_splits",
    "stationary_bootstrap_indices",
    "sharpe_t_stat",
    "sharpe_t_stat_autocorr",
    "sharpe_p_value",
    "periods_for_t_stat",
    "prob_at_least_one_false_win",
    "bonferroni_alpha",
    "tests_for_false_win_prob",
    "expected_false_wins",
    "lag_signal",
    "strategy_returns",
    "survivorship_bias",
    "walk_forward_splits",
    "expected_max_sharpe",
    "probabilistic_sharpe_ratio",
    "deflated_sharpe_ratio",
    "min_track_record_length",
    "check_strategy",
]
