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

