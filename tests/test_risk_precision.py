from decimal import Decimal, localcontext
import pytest
import numpy as np
import rhystic_math as rm


@pytest.mark.parametrize("n,x,c", [(10**9,499999999,.5),(100,0,.95),(100,100,.95),
                                    (10000,501,.95),(27,5,.8),(1000,11,.99)])
def test_deviance_against_decimal(n,x,c):
    with localcontext() as ctx:
        ctx.prec = 60
        a = Decimal(x)/n
        p = 1-Decimal(c)
        expected = 2*sum(count * (rate/null).ln() for count,rate,null in
                         [(x,a,p),(n-x,1-a,1-p)] if count)
        assert rm.kupiec_test(x,n,c)["stat"] == pytest.approx(float(expected), rel=1e-11, abs=1e-19)


def test_tail_extremes_and_fractional_weight():
    with np.errstate(over="raise"):
        assert rm.historical_var([-1e308, 1e308], .5) == 0
        assert rm.historical_expected_shortfall([-1e308]*4, .5) == 1e308
    assert rm.historical_expected_shortfall([-3, -1, 0, 0, 1], .7) == pytest.approx(7/3)
    with pytest.raises(ValueError):
        rm.historical_expected_shortfall([-1, 0], .5000000001)


def test_tail_selection_permutation_and_ties():
    rng = np.random.default_rng(721)
    for n in (11, 203, 4001):
        r = rng.integers(-8,9,size=n)/100
        for c in (.5, .77, .9):
            size = n*(1-c)
            weights = np.clip(size-np.arange(n),0,1)
            expected = -np.dot(np.sort(r), weights)/size
            assert rm.historical_expected_shortfall(r,c) == pytest.approx(expected,abs=1e-14)
            assert rm.historical_var(r,c) == pytest.approx(-np.quantile(r,1-c),abs=1e-14)


def test_guard_at_decimal_confidence():
    values = [-9, -4, -4, 1, 2]
    with pytest.raises(ValueError, match="one expected tail"):
        rm.historical_expected_shortfall(values, .9)
    assert rm.historical_expected_shortfall(values * 2, .9) == 9
