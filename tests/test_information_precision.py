from decimal import Decimal, localcontext
import math
import numpy as np
import pytest
import rhystic_math as rm


@pytest.mark.parametrize("p", [1e-180, 1e-200, 1e-300])
def test_rare_perfect_dependence(p):
    # For Y=X, I(X;Y)=H(X). Float64 rounds 1-p to 1.
    expected = -p * math.log2(p)
    actual = rm.mutual_information([[p, 0], [0, 1]])
    assert actual == pytest.approx(expected, rel=2e-15, abs=0)


@pytest.mark.parametrize("gap", [1e-14, 1e-9, 1e-5, .004, .008, .25, .5])
def test_js_decimal(gap):
    a, b = .5 + gap, .5 - gap
    with localcontext() as ctx:
        ctx.prec = 80
        x, y = Decimal(a), Decimal(b)
        m = (x+y)/2
        expected = sum(z * (z/m).ln() for z in [x,y] if z) / Decimal(2).ln()
    actual = rm.js_divergence([a, b], [b, a])
    assert actual == pytest.approx(float(expected), rel=2e-12, abs=0)


def test_js_two_disjoint_subnormal_bins():
    tiny = float(np.nextafter(0., 1.))
    assert rm.js_divergence([tiny,0,1], [0,tiny,1]) == tiny
