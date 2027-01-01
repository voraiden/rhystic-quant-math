"""Division IX: Computational Intelligence.

Classification metrics and hidden Markov models.
"""

from ._inherited.level10_research_ml import (
    precision,
    recall,
    f1_score,
    classification_metrics,
    stationary_distribution,
    expected_duration,
    hmm_filter,
    fit_gaussian_hmm,
)
from .native.diagnostics import (
    brier_score,
    population_stability_index,
)

NUMERAL = "IX"
TITLE = "Computational Intelligence"
__all__ = [
    "brier_score",
    "population_stability_index",
    "precision",
    "recall",
    "f1_score",
    "classification_metrics",
    "stationary_distribution",
    "expected_duration",
    "hmm_filter",
    "fit_gaussian_hmm",
]
