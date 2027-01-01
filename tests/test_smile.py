import math
import numpy as np
import pytest
from rhystic_math import derivatives as d


@pytest.mark.parametrize("nu,rho,kappa,days",[(.3,-.7,1.5,365),(.9,-.5,.5,730),(.4,.35,.1,91),(.001,-.7,1.,365)])
def test_heston_reference(nu,rho,kappa,days):
    ql=pytest.importorskip("QuantLib")
    settings=ql.Settings.instance()
    save=settings.evaluationDate
    try:
        now=ql.Date(2,1,2025)
        settings.evaluationDate=now
        def flat(r):
            return ql.YieldTermStructureHandle(ql.FlatForward(now,r,ql.Actual365Fixed()))
        proc=ql.HestonProcess(flat(.02),flat(.01),ql.QuoteHandle(ql.SimpleQuote(100)),.05,kappa,.035,nu,rho)
        engine=ql.AnalyticHestonEngine(ql.HestonModel(proc),1e-10,10000)
        for strike in [85,100,115]:
            for kind,call in [("call",ql.Option.Call),("put",ql.Option.Put)]:
                option=ql.VanillaOption(ql.PlainVanillaPayoff(call,strike),ql.EuropeanExercise(now+days))
                option.setPricingEngine(engine)
                a=d.heston(kind,100,strike,days/365,.02,.05,.035,kappa,nu,rho,.01)
                assert a["price"]==pytest.approx(option.NPV(),abs=2e-7)
    finally:settings.evaluationDate=save


def test_limits():
    args="call",100,100,1,.05
    bs=d.price("bsm",*args,.2)["price"]
    assert d.heston(*args,.04,.04,1.5,0.,-.7)["price"]==pytest.approx(bs,abs=1e-13)
    assert abs(d.heston(*args,.04,.04,1.5,.00001,-.7)["price"]-bs)<1e-5
    assert d.merton_jump(*args,.2,0,.2,.1)["price"]==pytest.approx(bs,abs=1e-13)
    assert d.merton_jump(*args,.2,10,0,0)["price"]==pytest.approx(bs,abs=1e-9)
    with pytest.raises(ValueError):d.heston(*args,.04,.04,1.,.2,1)
    with pytest.raises(ValueError):d.merton_jump(*args,.2,-1,-.2,.2)


@pytest.mark.parametrize("mu,lam",[(.15,1.2),(-.1,.5),(-.4,5.)])
def test_jump_characteristic_function(mu,lam):
    from scipy.integrate import quad
    import cmath
    # Invert a compound Poisson characteristic function independently of the mixture.
    sigma,sig,t=.2,.3,.8
    forward=100*math.exp(.02*t)
    discount=math.exp(-.03*t)
    drift=-(sigma**2/2+lam*math.expm1(mu+sig**2/2))
    def integrand(u):
        z=.5+1j*u
        jump=cmath.exp(mu*z+.5*sig**2*z*z)-1
        exponent=(drift*z+.5*sigma**2*z*z+lam*jump)*t+1j*u*math.log(forward/105)
        return cmath.exp(exponent).real/(.25+u*u)
    val=quad(integrand,0,100,epsabs=1e-12,epsrel=1e-12)[0]
    ref=discount*(forward-math.sqrt(forward*105)*val/math.pi)
    call,put=[d.merton_jump(kind,100,105,t,.03,sigma,lam,mu,sig,.01) for kind in ("call","put")]
    assert call["price"]==pytest.approx(ref,abs=call["truncation_bound"]+1e-11)
    assert call["price"]-put["price"]==pytest.approx(discount*(forward-105),abs=2e-9)


@pytest.mark.parametrize("beta",[0.,.5,1.])
def test_sabr(beta):
    ql=pytest.importorskip("QuantLib")
    strikes=[75.,90.,99.,100.,101.,115.,130.]
    a=.2*100**(1-beta)
    y=[ql.sabrVolatility(k,100,1.5,a,beta,.5,-.3) for k in strikes]
    for k,v in zip(strikes,y):
        assert d.sabr_vol(100,k,1.5,a,beta,-.3,.5)==pytest.approx(v,abs=1e-12)
    fit=d.fit_sabr(100,1.5,strikes,y,beta)
    assert fit["converged"]
    np.testing.assert_allclose([fit["alpha"],fit["nu"],fit["rho"]],[a,.5,-.3],rtol=1e-7)


def test_bad_smile():
    with pytest.raises(ValueError):d.fit_sabr(1,1,[1,2],[.2,.2],.5)
    with pytest.raises(ValueError):d.sabr_vol(-1,1,1,.1,1,0,.2)
    fit=d.fit_sabr(100,1,[70,80,90,100,110,120],[.2,.3,.1,.4,.5,.2],.5)
    assert not fit["converged"]
    flat=d.fit_sabr(100,1,[70,80,90,100,110,120],[.2]*6,1)
    assert not flat["converged"]


def test_heston_panel():
    ql=pytest.importorskip("QuantLib")
    settings=ql.Settings.instance()
    save=settings.evaluationDate
    try:
        now=ql.Date(2,1,2025)
        settings.evaluationDate=now
        curve=ql.YieldTermStructureHandle(ql.FlatForward(now,.01,ql.Actual365Fixed()))
        truth=[.05,.032,1.2,.4,-.55]
        proc=ql.HestonProcess(curve,curve,ql.QuoteHandle(ql.SimpleQuote(100)),truth[0],truth[2],truth[1],*truth[3:])
        engine=ql.AnalyticHestonEngine(ql.HestonModel(proc),1e-10,10000)
        def call(day,k):
            option=ql.VanillaOption(ql.PlainVanillaPayoff(ql.Option.Call,k),ql.EuropeanExercise(now+day))
            option.setPricingEngine(engine)
            return option.NPV()
        strikes=[85,95,105,115]
        days=[100,365,730]
        times=[day/365 for day in days]
        quotes=[[call(day,k) for k in strikes] for day in days]
        fit=d.fit_heston(100,.01,times,strikes,quotes,yield_rate=.01,tolerance=1e-5)
        assert fit["converged"]
        estimates=[fit[k] for k in ["initial","long_run","speed","vol_of_vol","rho"]]
        np.testing.assert_allclose(estimates,truth,atol=1e-5,rtol=1e-5)
        assert d.heston("call",100,100,200/365,.01,*estimates,.01)["price"]==pytest.approx(call(200,100),abs=1e-5)
        failed=d.fit_heston(100,.01,times,strikes,quotes,yield_rate=.01,iterations=1)
        assert not failed["converged"]
        quotes[0][0]=0.
        with pytest.raises(ValueError):d.fit_heston(100,.01,times,strikes,quotes,yield_rate=.01)
    finally:settings.evaluationDate=save

