import math
import pytest
from scipy.optimize import brentq
import rhystic_math as rm


def tail_quantile(probability):
    return brentq(lambda x: math.erfc(x / math.sqrt(2))/2 - probability, 0, 40, xtol=1e-13)


@pytest.mark.parametrize("trials", [2, 10, 10**9, 10**18, 10**100, 10**300])
def test_extreme_selection_benchmark(trials):
    g = 0.5772156649015329
    ref = (1-g)*tail_quantile(1/trials) + g*tail_quantile((1/trials)/math.e)
    assert rm.expected_max_sharpe(trials, 1) == pytest.approx(ref, abs=1e-12)
    assert rm.expected_max_sharpe(trials, 0) == 0
