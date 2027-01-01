"""Division I: Foundations.

Probability, expectation and sampling error.
"""

from ._inherited.level01_probability import (
    bayes_rule,
    bayes_posterior,
    expected_sum,
    expected_portfolio_pnl,
    expected_fixed_points,
    variance,
    variance_of_sum,
    total_expectation,
    expected_trials_until_success,
    geometric_pmf,
    poisson_pmf,
    poisson_cdf,
    normal_coverage,
    coupon_collector_expectation,
)
from ._inherited.level02_statistics import (
    standard_error,
    sample_standard_error,
    required_sample_size,
)
from .native.information import (
    shannon_entropy,
    kl_divergence,
    js_divergence,
    conditional_entropy,
    mutual_information,
    beta_binomial_posterior,
)

NUMERAL = "I"
TITLE = "Foundations"
__all__ = [
    "shannon_entropy",
    "kl_divergence",
    "js_divergence",
    "conditional_entropy",
    "mutual_information",
    "beta_binomial_posterior",
    "bayes_rule",
    "bayes_posterior",
    "expected_sum",
    "expected_portfolio_pnl",
    "expected_fixed_points",
    "variance",
    "variance_of_sum",
    "total_expectation",
    "expected_trials_until_success",
    "geometric_pmf",
    "poisson_pmf",
    "poisson_cdf",
    "normal_coverage",
    "coupon_collector_expectation",
    "standard_error",
    "sample_standard_error",
    "required_sample_size",
]
