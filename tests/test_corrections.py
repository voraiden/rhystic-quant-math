"""One regression test for each defect corrected in the M001 audit."""

import math

import numpy as np
import pytest

import rhystic_math as rm

NAN = float("nan")
CONSTANT = [0.001] * 20
NOISE = np.random.default_rng(0).normal(0, 0.01, 60)
INDEFINITE = [[1e-12, 2e-12], [2e-12, 1e-12]]
ASYMMETRIC = [[1.0, 0.9], [0.0, 1.0]]
CALL = (100, 100, 0.05, 0.2, 1)

REJECTED = {
    "bayes_rule": lambda: rm.bayes_rule(0.0, 0.9, 0.5),
    "variance_of_sum": lambda: rm.variance_of_sum(1e-12, 1e-12, -5e-12),
    "poisson_pmf": lambda: rm.poisson_pmf(1, NAN),
    "poisson_cdf": lambda: rm.poisson_cdf(1, NAN),
    "sharpe_ratio": lambda: rm.sharpe_ratio(CONSTANT),
    "sharpe_t_stat_autocorr": lambda: rm.sharpe_t_stat_autocorr(CONSTANT),
    "correlation": lambda: rm.correlation(CONSTANT, NOISE[:20]),
    "r_squared": lambda: rm.r_squared(CONSTANT, NOISE[:20]),
    "ols_beta_one_variable": lambda: rm.ols_beta_one_variable(CONSTANT, NOISE[:20]),
    "ols_fit": lambda: rm.ols_fit(CONSTANT, NOISE[:20]),
    "ols_beta": lambda: rm.ols_beta(np.ones((5, 2)), np.arange(5.0)),
    "beta": lambda: rm.beta(NOISE[:20], CONSTANT),
    "autocorrelation": lambda: rm.autocorrelation(CONSTANT, 1),
    "hedge_ratio": lambda: rm.hedge_ratio(NOISE[:20], CONSTANT),
    "mean_reversion_speed": lambda: rm.mean_reversion_speed(CONSTANT),
    "covariance_from_vols_corr": lambda: rm.covariance_from_vols_corr([0.1, 0.2], [[2.0, 0.0], [0.0, 1.0]]),
    "portfolio_variance": lambda: rm.portfolio_variance([1, -1], INDEFINITE),
    "portfolio_volatility": lambda: rm.portfolio_volatility([0.5, 0.5], ASYMMETRIC),
    "pca_explained_variance": lambda: rm.pca_explained_variance([[1, 2], [2, 1]]),
    "pca_components": lambda: rm.pca_components([[1, 2], [2, 1]]),
    "condition_number": lambda: rm.condition_number(ASYMMETRIC),
    "min_variance_weights": lambda: rm.min_variance_weights(ASYMMETRIC),
    "mean_variance_weights": lambda: rm.mean_variance_weights([0.1, 0.2], [[1, 1], [1, 1 + 1e-15]]),
    "mean_variance_weights_budget": lambda: rm.mean_variance_weights_budget([0.1, 0.2], INDEFINITE),
    "equality_constrained_quadratic": lambda: rm.equality_constrained_quadratic(
        [[1, 0], [0, -1]], [0, 0], [[1, 0]], [1]),
    "garch_next_variance": lambda: rm.garch_next_variance(0.01, 1e-4, NAN, 0.1, 0.8),
    "garch_long_run_variance": lambda: rm.garch_long_run_variance(NAN, 0.1, 0.8),
    "garch_variance_path": lambda: rm.garch_variance_path(NOISE, NAN, 0.1, 0.8),
    "garch_neg_loglik": lambda: rm.garch_neg_loglik([1e-6, NAN, 0.8], NOISE),
    "garch_forecast": lambda: rm.garch_forecast(-1.0, 1e-6, 0.1, 0.8, 5),
    "d1_d2": lambda: rm.d1_d2(100, 100, 0.05, NAN, 1),
    "black_scholes_call": lambda: rm.black_scholes_call(NAN, 100, 0.05, 0.2, 1),
    "black_scholes_put": lambda: rm.black_scholes_put(100, 100, 0.05, NAN, 1),
    "delta": lambda: rm.delta(100, 100, 0.05, NAN, 1),
    "gamma": lambda: rm.gamma(100, 100, 0.05, NAN, 1),
    "vega": lambda: rm.vega(100, 100, 0.05, NAN, 1),
    "theta": lambda: rm.theta(100, 100, 0.05, NAN, 1),
    "rho": lambda: rm.rho(100, 100, 0.05, NAN, 1),
    "implied_vol": lambda: rm.implied_vol(rm.black_scholes_call(143, 100, 0.0, 0.05, 1), 143, 100, 0.0, 1),
    "probabilistic_sharpe_ratio": lambda: rm.probabilistic_sharpe_ratio(0.1, 0.0, 100, skew=2.0, kurtosis=3.0),
    "deflated_sharpe_ratio": lambda: rm.deflated_sharpe_ratio(0.1, 10, 0.05, 100, skew=2.0, kurtosis=3.0),
    "classification_metrics": lambda: rm.classification_metrics([2, 0], [1, 0]),
    "stationary_distribution": lambda: rm.stationary_distribution(np.eye(2)),
    "fit_gaussian_hmm": lambda: rm.fit_gaussian_hmm(CONSTANT),
}


@pytest.mark.parametrize("name", sorted(REJECTED))
def test_invalid_input_is_rejected(name):
    with pytest.raises(ValueError):
        REJECTED[name]()


def test_variance_with_a_large_offset():
    assert rm.variance([1e9 + 1, 1e9 + 2, 1e9 + 3], [1 / 3] * 3) == pytest.approx(2 / 3)


def test_small_probabilities_keep_precision():
    assert rm.normal_coverage(1e-12) == pytest.approx(math.sqrt(2 / math.pi) * 1e-12, rel=1e-6, abs=0)
    assert rm.prob_at_least_one_false_win(10, 1e-18) == pytest.approx(1e-17, rel=1e-9, abs=0)
    assert rm.tests_for_false_win_prob(1e-12, 1e-6) == pytest.approx(1e-6, rel=1e-5)


def test_small_scale_indefinite_matrix():
    assert not rm.is_positive_semidefinite(INDEFINITE)


def test_parity_with_dividends():
    call = rm.black_scholes_call(*CALL, q=0.03)
    put = rm.black_scholes_put(*CALL, q=0.03)
    assert rm.put_from_call(call, 100, 100, 0.05, 1, q=0.03) == pytest.approx(put)
    assert rm.call_from_put(put, 100, 100, 0.05, 1, q=0.03) == pytest.approx(call)
    assert rm.parity_gap(call, put, 100, 100, 0.05, 1, q=0.03) == pytest.approx(0, abs=1e-9)


def test_adf_critical_values_depend_on_sample_size():
    short = rm.adf_test(NOISE[:25])["crit"]
    long = rm.adf_test(np.tile(NOISE, 50))["crit"]
    assert str(short) != str(long)


def test_ruin_with_a_large_target_does_not_overflow():
    assert rm.gamblers_ruin_unfair(5000, 10000, 0.4) == pytest.approx(0, abs=1e-12)


def test_hmm_filter_survives_an_outlier():
    probs = np.asarray(rm.hmm_filter([0.0, 5.0], [[0.9, 0.1], [0.1, 0.9]], [0, 0], [0.01, 0.02]))
    assert probs[-1][1] > 0.99


def test_walk_forward_splits_is_callable_from_json():
    import json

    from rhystic_math.ai import core

    result = core.execute("walk_forward_splits", {"n": 20, "train_size": 10, "test_size": 5})
    assert result["ok"] and json.dumps(result)


def test_every_correction_has_a_regression_test():
    from rhystic_math.metadata import CORRECTIONS

    covered_elsewhere = {
        "ledoit_wolf_intensity", "ledoit_wolf_covariance", "scaled_identity_target", "constant_correlation_target",
        "expected_max_sharpe",  # tests/test_selection_tail.py
        "simple_returns", "log_returns",  # tests/test_return_precision.py
        "variance", "normal_coverage", "prob_at_least_one_false_win", "tests_for_false_win_prob",
        "is_positive_semidefinite", "put_from_call", "call_from_put", "parity_gap", "adf_test",
        "gamblers_ruin_unfair", "hmm_filter", "walk_forward_splits"}
    assert set(CORRECTIONS) <= set(REJECTED) | covered_elsewhere
