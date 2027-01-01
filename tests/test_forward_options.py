import math
import numpy as np
import pytest
from rhystic_math.native.forward_options import price,greeks,implied,surface


@pytest.mark.parametrize("model",["black76","bachelier","bsm"])
def test_quantlib(model):
    ql=pytest.importorskip("QuantLib")
    rng=np.random.default_rng(187)
    for _ in range(100):
        t=10**rng.uniform(-4,.7)
        rate=rng.uniform(-.1,.15)
        q=.02 if model=="bsm" else 0.
        x=rng.uniform(-50,50) if model=="bachelier" else rng.uniform(10,200)
        v=rng.uniform(.1,2)*(10 if model=="bachelier" else 1)
        s=v*math.sqrt(t)
        f=x*math.exp((rate-q)*t) if model=="bsm" else x
        k=f+rng.normal()*s if model=="bachelier" else f*math.exp(rng.normal()*s)
        ref=ql.bachelierBlackFormula if model=="bachelier" else ql.blackFormula
        for kind,code in [("call",ql.Option.Call),("put",ql.Option.Put)]:
            expected=ref(code,k,f,s,math.exp(-rate*t))
            out=price(model,kind,x,k,t,rate,v,q)
            assert out["converged"]
            assert out["price"]==pytest.approx(expected,abs=2e-12,rel=2e-11)


@pytest.mark.parametrize("model,x,k,v,q",[("black76",98,101,.25,0),("bsm",98,101,.25,.01),
                                         ("bachelier",-12,-10,5.,0)])
@pytest.mark.parametrize("kind",["call","put"])
def test_all_sensitivities(model,x,k,v,q,kind):
    args=dict(model=model,kind=kind,underlying=x,strike=k,years=.8,rate=-.02,volatility=v,yield_rate=q)
    exact=greeks(**args)
    other=price(**{**args,"kind":"put" if kind=="call" else "call"})["price"]
    val=price(**args)["price"]
    d=math.exp(.02*.8)
    assert val-other==pytest.approx((1 if kind=="call" else -1)*(
        x*(math.exp(-q*.8) if model=="bsm" else d)-k*d))
    def derive(field,source):
        h=1e-4*max(1.,abs(args[field]))
        def evaluate(step):
            a={**args,field:args[field]+step*h}
            return price(**a)["price"] if source=="price" else greeks(**a)[source]
        return (evaluate(-2)-8*evaluate(-1)+8*evaluate(1)-evaluate(2))/(12*h)
    for name,field,source in [
            ("delta","underlying","price"),("gamma","underlying","delta"),
            ("vega","volatility","price"),("theta","years","price"),("rho","rate","price"),
            ("vanna","underlying","vega"),("volga","volatility","vega"),
            ("charm","years","delta"),("speed","underlying","gamma"),
            ("color","years","gamma"),("zomma","volatility","gamma"),("veta","years","vega")]:
        ref=derive(field,source)*(-1 if field=="years" else 1)
        assert exact[name]==pytest.approx(ref,rel=1e-7,abs=1e-9),name
    assert implied(model,kind,x,k,.8,-.02,val,q)["volatility"]==pytest.approx(v,rel=1e-10)


def test_limits_and_invalid():
    assert price("bachelier","put",-20,-10,0,0,3)["price"]==10
    assert price("black76","call",10,9,1,0,0)["price"]==1
    assert price("black76","call",100,100,1e-24,0,.5)["price"]==pytest.approx(50e-12/math.sqrt(2*math.pi),abs=1e-23)
    for bad in [0,-1,float("inf"),float("nan")]:
        with pytest.raises(ValueError):
            price("black76","call",bad,10,1,0,.2)
    for bad in [-1,100,110]:
        with pytest.raises(ValueError):
            implied("black76","call",100,100,1,0,bad)
    with pytest.raises(ValueError):
        greeks("bsm","call",100,100,0,0,.2)


def test_surface():
    strikes=[90,100,110]
    years=[.5,1.]
    quotes=[[price("black76","call",100,k,t,0,.2)["price"] for k in strikes] for t in years]
    def build(rows):
        return surface(strikes,years,rows,[100,100],0)
    np.testing.assert_allclose(build(quotes)["volatility"],.2,atol=1e-10)
    with pytest.raises(ValueError,match="calendar"):
        build(quotes[::-1])
    with pytest.raises(ValueError,match="butterfly"):
        build([[13,12,2],quotes[1]])
