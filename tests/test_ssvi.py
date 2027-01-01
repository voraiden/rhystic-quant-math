import math
import numpy as np
import pytest
from scipy.special import ndtr
from rhystic_math import derivatives as d

T=[.25,1.,2.]
W=[.01,.045,.1]
K=[-.3,-.1,0.,.12,.25]

def test_flat_and_limits():
    z=d.ssvi_grid(T,[.01,.04,.08],0,-.5,K,[.25,.75,1.9,2.])
    for field in ("volatility","local_volatility"):
        np.testing.assert_allclose(z[field],.2,rtol=1e-12)
    with pytest.raises(ValueError):d.ssvi_grid(T,W,1.8,.9,K,[1.])
    with pytest.raises(ValueError):d.ssvi_grid(T,W,.7,.2,K,[.1])
    with pytest.raises(ValueError):d.ssvi_grid(T,[.1,.09,.1],.3,0.,K,[.7])

@pytest.mark.parametrize("k",[-.1,0.,.15])
@pytest.mark.parametrize("t",[.7,1.5])
def test_dupire_by_call_derivatives(k,t):
    # Independent normalized Black price and finite differences in strike, time.
    def call(strike,time):
        m=np.interp(time,T,W)
        x=.65*math.log(strike)/math.sqrt(m*(1+m))
        s=math.sqrt(m*(1-.4*x+math.sqrt(1-.8*x+x*x))/2)
        h=-math.log(strike)/s+s/2
        return ndtr(h)-strike*ndtr(h-s)
    z=d.ssvi_grid(T,W,.65,-.4,[k],[t])
    s=math.exp(k)
    h=1e-4
    ct=(call(s,t+h)-call(s,t-h))/(2*h)
    ckk=(call(s+h,t)-2*call(s,t)+call(s-h,t))/h**2
    assert z["local_volatility"][0][0]==pytest.approx(math.sqrt(2*ct/(s*s*ckk)),rel=2e-6)

def test_joint_fit():
    z=d.ssvi_grid(T,W,.65,-.4,K,T)
    f=d.fit_ssvi(T,K,z["volatility"])
    assert f["converged"] and f["stable"]
    assert f["eta"]==pytest.approx(.65,abs=1e-9)
    assert f["rho"]==pytest.approx(-.4,abs=1e-9)
    assert not d.fit_ssvi(T,K,[[.2]*5]*3)["converged"]
    z["volatility"][1][0]=.01
    with pytest.raises(ValueError):d.fit_ssvi(T,K,z["volatility"])
