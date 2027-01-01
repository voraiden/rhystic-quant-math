"""Synthetic financial workflow checks. Frozen design e5fc738."""
import json
import math
import platform
from pathlib import Path

import numpy as np
import scipy
import rhystic_math as rm


def summary(series: np.ndarray) -> dict:
    se = rm.newey_west_se(np.ones(len(series)),series,10,False)["se"][0]
    return dict(n=len(series),mean=float(series.mean()),hac_se=se)


def pairs(rng: np.random.Generator) -> dict:
    b = 4 + np.cumsum(rng.normal(0,.01,752))
    u = rng.normal(0,.005,len(b))
    for i in range(1,len(u)):
        u[i] += .85*u[i-1]
    a = .25 + .95*b + u
    beta, intercept = rm.hedge_ratio(a[:500],b[:500])
    gate = rm.coint_test(a[:500],b[:500],lags=5)
    residual = a - intercept - beta*b
    score = -np.tanh(residual[500:750]/residual[:500].std(ddof=1))
    w = np.outer(score,[1,-beta])/(1+abs(beta))
    if not gate["cointegrated_5pct"]:
        w[:] = 0
    # Scores 500..749, entry 501..750, exit 502..751.
    returns = np.expm1(np.diff(np.column_stack([a,b])[501:],axis=0))
    pnl = np.sum(w*returns,axis=1)
    traded = np.abs(np.diff(w,axis=0,prepend=np.zeros((1,2)))).sum(axis=1)
    traded[-1] += np.abs(w[-1]).sum()
    return dict(beta=beta,train_gate=bool(gate["cointegrated_5pct"]),stat=gate["stat"],
                mean_gross=float(np.mean(np.abs(w).sum(axis=1))),mean_traded=float(traded.mean()),
                net_by_bps={str(fee):summary(pnl-traded*fee/10000) for fee in (0,5,20)})


def factors(rng: np.random.Generator) -> dict:
    f = rng.normal(0,.01,(750,3))
    y = f @ [1.1,-.35,.55] + rng.normal(0,.006,len(f))
    errors = []
    coefficients = []
    for k in (1,3):
        fit = rm.ols_factor_loadings(y[:500],f[:500,:k])
        errors.append(y[500:] - fit[0] - f[500:,:k]@fit[1:])
        coefficients.append(fit.tolist())
    return dict(coefficients=coefficients,rmse=np.sqrt(np.mean(np.square(errors),axis=1)).tolist(),
                squared_loss_difference=summary(errors[1]**2-errors[0]**2))


def volatility(rng: np.random.Generator) -> dict:
    omega, alpha, beta = .000002, .10, .88
    truth = np.empty(750)
    truth[0] = .0001
    shocks = rng.standard_normal(750)
    for i in range(1,len(truth)):
        truth[i] = omega + (alpha*shocks[i-1]**2+beta)*truth[i-1]
    r = np.sqrt(truth)*shocks
    pred = rm.garch_variance_path(r,omega,alpha,beta,init_var=.0001)
    np.testing.assert_allclose(pred,truth,rtol=1e-13,atol=0.)
    constant = np.var(r[:500])
    def loss(v):
        return np.log(v)+r[500:]**2/v
    return dict(training_variance=float(constant),max_error=float(max(abs(pred-truth))),
                qlike_difference=summary(loss(pred[500:])-loss(constant)))


def allocation() -> list[dict]:
    rows = []
    for fee,tilt in zip((0.,.01,.04,.06),(.2,.2,.1,0.)):
        out = rm.constrained_rebalance([.1,0],[[.1,0],[0,.1]],[.5,.5],[.8,.8],[fee,fee],.2)
        np.testing.assert_allclose(out["weights"],[.5+tilt,.5-tilt],atol=1e-8)
        assert abs(out["cost"]-2*fee*tilt)<1e-8
        rows.append(dict(fee=fee,**out))
    return rows


def hedge(rng: np.random.Generator) -> dict:
    steps, paths, sigma = 52, 4096, .2
    s = np.full(paths,100.)
    old = np.zeros(paths)
    fees = np.zeros(paths)
    gains = np.zeros(paths)
    premium = rm.black_scholes_call(100.,100.,0.,sigma,1.)
    for t in range(steps):
        shares = rm.delta(s,100.,0.,sigma,(steps-t)/steps)
        fees += np.abs(shares-old)*s*.0001
        following = s*np.exp(sigma/math.sqrt(steps)*rng.standard_normal(paths)-.5*sigma**2/steps)
        gains += shares*(following-s)
        old, s = shares, following
    fees += np.abs(old)*s*.0001
    naked = premium-np.maximum(s-100,0.)
    def describe(v):
        sd = float(v.std(ddof=1))
        return dict(mean=float(v.mean()),std=sd,mean_se=sd/math.sqrt(paths))
    return dict(premium=premium,no_hedge=describe(naked),weekly=describe(naked+gains),
                weekly_net=describe(naked+gains-fees),mean_fee=float(fees.mean()))


def execution() -> dict:
    p, q = [100.02,100.05],[300,500]
    costs = [rm.implementation_shortfall("buy",100,p,q,1000,m) for m in (100.1,100.4)]
    np.testing.assert_allclose(costs,[51.,111.],atol=1e-9,rtol=0.)
    return dict(fill_vwap=rm.vwap(p,q),shortfall=costs,filled_cost=31.,unfilled_shares=200)


def run() -> dict:
    streams = [np.random.default_rng(s) for s in np.random.SeedSequence(431).spawn(4)]
    return dict(design="e5fc738",seed=431,python=platform.python_version(),numpy=np.__version__,
                scipy=scipy.__version__,pairs=pairs(streams[0]),factors=factors(streams[1]),
                volatility=volatility(streams[2]),allocation=allocation(),
                hedge=hedge(streams[3]),execution=execution())


if __name__ == "__main__":
    report = run()
    Path(__file__).with_name("results.json").write_text(json.dumps(report,allow_nan=False,indent=2)+"\n",
                                                       encoding="utf8")
    print({k:v for k,v in report.items() if k!="allocation"})
