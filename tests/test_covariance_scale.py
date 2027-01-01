import numpy as np
import pytest
from sklearn.covariance import LedoitWolf
import rhystic_math as rm


@pytest.mark.parametrize("scale",[1e-100,1.,1e100])
def test_shrinkage_change_of_units(scale):
    x = np.random.default_rng(31).normal(size=(100,6))*[1,1,1,1,1,4]
    ref = LedoitWolf().fit(x)
    with np.errstate(over="raise",invalid="raise"):
        c, delta = rm.ledoit_wolf_covariance(x * scale)
    assert delta == pytest.approx(ref.shrinkage_, rel=1e-12, abs=0.)
    np.testing.assert_allclose(c/scale/scale, ref.covariance_, rtol=1e-11, atol=1e-14)


def test_pca_trace_overflow_and_identity_target():
    s = np.eye(3)*1e308
    with np.errstate(over="raise",invalid="raise"):
        np.testing.assert_allclose(rm.pca_explained_variance(s), np.ones(3)/3)
        shares, q = rm.pca_components(s, 2)
        np.testing.assert_allclose(shares, [1/3,1/3])
        np.testing.assert_allclose(q.T@q, np.eye(2))
        np.testing.assert_array_equal(rm.scaled_identity_target(s), s)


def test_tiny_correlation_and_degenerate_design():
    for rho in (1e-17, -1e-17):
        s = np.array([[1,rho],[rho,1]])
        np.testing.assert_array_equal(rm.constant_correlation_target(s), s)
    with pytest.raises(ValueError):
        rm.ledoit_wolf_intensity(np.empty((4,0)))


def test_shrinkage_constant_levels_and_unrepresentable_variance():
    estimate, _ = rm.ledoit_wolf_covariance([[.01,.03]]*100)
    np.testing.assert_array_equal(estimate, np.zeros((2,2)))
    with pytest.raises(ValueError, match="underflow"):
        rm.ledoit_wolf_covariance([[1e-200, 2e-200], [2e-200, 1e-200]])


def test_sample_gram_would_overflow_before_division():
    rows = [[1e154,1e154],[-1e154,-1e154]]*10
    estimate, _ = rm.ledoit_wolf_covariance(rows)
    assert np.all(np.isfinite(estimate))
    np.testing.assert_allclose(np.diag(estimate),1e308,rtol=1e-14)
