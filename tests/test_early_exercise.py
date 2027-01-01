import math
import pytest
from rhystic_math import derivatives as d


def reference(kind,r,q,style,cash):
    ql=pytest.importorskip("QuantLib")
    settings=ql.Settings.instance()
    save=settings.evaluationDate
    try:
        now=ql.Date(2,1,2025)
        settings.evaluationDate=now
        dc=ql.Actual365Fixed()
        expiry=now+365
        def curve(x):
            return ql.YieldTermStructureHandle(ql.FlatForward(now,x,dc))
        process=ql.BlackScholesMertonProcess(ql.QuoteHandle(ql.SimpleQuote(100)),curve(q),curve(r),
                ql.BlackVolTermStructureHandle(ql.BlackConstantVol(now,ql.NullCalendar(),.2,dc)))
        payoff=ql.PlainVanillaPayoff(ql.Option.Call if kind=="call" else ql.Option.Put,100)
        ex=ql.AmericanExercise(now,expiry) if style=="american" else ql.EuropeanExercise(expiry)
        option=ql.VanillaOption(payoff,ex)
        schedule=ql.DividendVector([now+day for day,amt in cash],[amt for day,amt in cash])
        option.setPricingEngine(ql.FdBlackScholesVanillaEngine(process,schedule,900,1200,4))
        return option.NPV()
    finally:settings.evaluationDate=save


@pytest.mark.parametrize("kind,r,q,style,cash",[
    ("put",.05,0.,"american",[]),("call",.02,.07,"american",[]),
    ("call",.05,0.,"american",[(146,5.)]),("put",.05,0.,"american",[(73,2.),(219,2.)]),
    ("put",-.01,.02,"european",[(146,5.)]),("call",-.01,.01,"european",[])])
def test_reference(kind,r,q,style,cash):
    ref=reference(kind,r,q,style,cash)
    args=kind,100,100,1,r,.2
    a=d.finite_difference(*args,style=style,yield_rate=q,dividends=[[day/365,x] for day,x in cash])
    assert a["converged"] and a["price"]==pytest.approx(ref,abs=.004)
    if not cash:
        b=d.trinomial(*args,style=style,yield_rate=q)
        assert b["converged"] and b["price"]==pytest.approx(ref,abs=.004)


@pytest.mark.parametrize("kind,r,q",[("call",.05,0.),("put",-.01,.02)])
def test_european_convergence(kind,r,q):
    args=kind,100,100,1,r,.2
    exact=d.price("bsm",*args,q)["price"]
    for engine in [d.finite_difference,d.trinomial]:
        z=engine(*args,yield_rate=q,style="european")
        assert abs(z["price"]-exact)<abs(z["coarse"]-exact)<.01
        assert not engine(*args,yield_rate=q,style="european",tolerance=1e-10)["converged"]
    est=d.least_squares_mc(*args,yield_rate=q,dates=1,paths=80000,seed=123)
    assert abs(est["price"]-exact)<4*est["standard_error"] and est["converged"]


def test_stopping_policy():
    args="put",100,100,1,.05,.2
    monthly=d.trinomial(*args,style="bermudan",steps=600,dates=12)
    european=d.trinomial(*args,style="european",steps=600)
    american=d.trinomial(*args,steps=600)
    assert european["price"]<monthly["price"]<american["price"]
    mc=d.least_squares_mc(*args,dates=12,paths=60000,seed=415)
    assert mc["training_paths"]==mc["valuation_paths"]==60000
    assert abs(mc["price"]-monthly["price"])<.06+4*mc["standard_error"]
    assert mc==d.least_squares_mc(*args,dates=12,paths=60000,seed=415)


def test_invalid():
    args="call",100,100,1,.05,.2
    for kw in (dict(dividends=[[.123,1]]),dict(dividends=[[.5,1],[.5,2]]),dict(dividends=[[1,1]])):
        with pytest.raises(ValueError):d.finite_difference(*args,**kw)
    with pytest.raises(ValueError):d.least_squares_mc(*args,dates=128,paths=500000)
    with pytest.raises(ValueError):d.least_squares_mc("call",1,100,1,.05,.2)
    with pytest.raises(ValueError):d.trinomial(*args,steps=20,style="bermudan",dates=6)
    with pytest.raises(ValueError):d.trinomial("call",100,100,1,.5,.001,steps=2)
