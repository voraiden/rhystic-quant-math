from decimal import Decimal, localcontext
import numpy as np
import pytest
import rhystic_math as rm


@pytest.mark.parametrize("price", [1e-300, 1e-20, 1., 1e20, 1e200, 1e308])
def test_adjacent_prices(price):
    upper = float(np.nextafter(price, np.inf))
    series = [price, upper, price]
    with localcontext() as ctx:
        ctx.prec = 90
        ratios = [Decimal(b) / Decimal(a) for a, b in zip(series, series[1:])]
        simple = [float(r - 1) for r in ratios]
        logs = [float(r.ln()) for r in ratios]
    np.testing.assert_array_max_ulp(rm.log_returns(series), logs, maxulp=2)
    np.testing.assert_array_max_ulp(rm.simple_returns(series), simple, maxulp=1)


def test_large_log_jumps_without_intermediate_overflow():
    lo, hi = float(np.nextafter(0., 1.)), float(np.finfo(float).max)
    with localcontext() as ctx:
        ctx.prec = 90
        expected = float((Decimal(hi)/Decimal(lo)).ln())
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        np.testing.assert_array_max_ulp(rm.log_returns([lo, hi, lo]),
                                        [expected, -expected], maxulp=2)


@pytest.mark.parametrize("fn", [rm.simple_returns, rm.log_returns])
def test_price_matrix_must_not_be_flattened(fn):
    with pytest.raises(ValueError):
        fn([[100., 101.], [20., 21.]])
