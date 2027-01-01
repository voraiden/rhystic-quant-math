import math
import numpy as np
import pytest
from scipy.optimize import root
import rhystic_math as rm


@pytest.mark.parametrize("exposure", [1e-308, 1., 1e308])
@pytest.mark.parametrize("variance", [1e-308, 1., 1e308])
def test_scale_free_statistics(exposure, variance):
    weights = [exposure, exposure]
    cov = [[variance, 0.], [0., variance]]
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        assert rm.effective_number_of_assets(weights) == 2
        assert rm.risk_contributions(weights, cov) == pytest.approx([.5, .5], abs=1e-14)
        assert rm.diversification_ratio(weights, cov) == pytest.approx(math.sqrt(2), abs=1e-14)
        assert rm.risk_parity_weights(cov) == pytest.approx([.5, .5], abs=1e-14)


def test_parity_against_independent_log_space_root():
    rng = np.random.default_rng(1952)
    for n in (2, 8, 32):
        factor = rng.normal(size=(n, 4))
        c = factor @ factor.T / 4 + np.eye(n)
        def residual(y):
            x = np.exp(y)
            return c @ x - np.exp(-y)
        ref = root(residual, np.zeros(n), tol=1e-11)
        assert ref.success and max(abs(ref.fun)) < 1e-9
        x = np.exp(ref.x)
        np.testing.assert_allclose(rm.risk_parity_weights(c, tol=1e-13),
                                   x / x.sum(), rtol=1e-9, atol=1e-12)


def test_short_contributions_can_be_negative():
    actual = rm.risk_contributions([1e308, -5e307], [[1, .75], [.75, 1]])
    assert actual == pytest.approx([1.25, -.25], abs=1e-14)



@pytest.mark.parametrize("scale", [1e-308, 1e-20, 1., 1e20, 1e307])
def test_budget_independent_of_common_return_and_covariance_units(scale):
    cov = np.diag([scale, 2*scale, 4*scale])
    for common in (0., 1., -1e100):
        actual = rm.mean_variance_weights_budget([common]*3, cov)
        np.testing.assert_allclose(actual, [4/7, 2/7, 1/7], rtol=1e-14)
    np.testing.assert_allclose(rm.min_variance_weights(cov), [4/7, 2/7, 1/7], rtol=1e-14)


def test_budget_shift_invariance_and_first_order_conditions():
    mu = np.array([.125, .25, .5])
    cov = np.array([[1, .1, .2], [.1, 2, .3], [.2, .3, 3]])
    w = rm.mean_variance_weights_budget(mu + 2**40, cov, 3)
    gradient = mu - 3*cov@w
    assert abs(sum(w)-1) < 1e-14
    np.testing.assert_allclose(gradient, gradient[0], atol=1e-14, rtol=0)


def test_unrepresentable_budget_fails():
    with pytest.raises(ValueError, match="budget"):
        rm.mean_variance_weights_budget([0.,1.], np.eye(2)*1e-20)
