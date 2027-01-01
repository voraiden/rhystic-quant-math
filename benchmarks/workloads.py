"""Synthetic benchmarks with input preparation and independent checks outside timing."""
import json
import platform
import statistics
import time
import tracemalloc

import numpy as np
import scipy
from scipy.stats import spearmanr
import rhystic_math as rm
from benchmarks.verify_black_scholes import reference


def measure(fn, metric, check):
    output = fn()
    value = float(check(output))
    timings = []
    for _ in range(5):
        t0 = time.perf_counter()
        fn()
        timings.append((time.perf_counter()-t0)*1000)
    tracemalloc.start()
    fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return dict(median_ms=statistics.median(timings),peak_traced_bytes=peak,metric=metric,error=value)


def run():
    rng = np.random.default_rng(148)
    results = {}
    x = rng.normal(size=(512,128))
    c = x.T@x/512
    def reconstruction(out):
        values, q = out
        return np.linalg.norm((q*values)@q.T-c)/np.linalg.norm(c)
    results["eigen_128"] = measure(lambda:rm.eigen_decomposition(c),"relative Frobenius",reconstruction)
    windows = np.lib.stride_tricks.sliding_window_view(rng.normal(size=1062),63)
    expected = np.std(windows,axis=1,ddof=1)/np.sqrt(63)
    results["rolling_se_1000x63"] = measure(
        lambda:np.array([rm.sample_standard_error(row) for row in windows]),
        "max absolute vs vectorized sample SE",lambda v:np.max(abs(v-expected)))
    strikes = np.linspace(60,140,10000)
    idx = np.arange(0,len(strikes),500)
    prices = np.array([reference(100,k,.03,.2,1,True) for k in strikes[idx]])
    results["call_10000"] = measure(lambda:rm.black_scholes_call(100,strikes,.03,.2,1.),
                                     "max absolute vs 20 payoff integrals",lambda v:max(abs(v[idx]-prices)))
    exact = reference(100,100,.03,.2,1,True)
    results["mc_200000"] = measure(
        lambda:rm.monte_carlo_option_price(100,100,.03,.2,1.,n_paths=200000,seed=148),
        "absolute price error in reported standard errors",lambda v:abs(v["price"]-exact)/v["std_error"])
    scores = rng.normal(size=(252,1000))
    levels = np.exp(np.cumsum(.01*rng.normal(size=(254,1000)),axis=0))
    expected_ic = [spearmanr(scores[t],levels[t+2]/levels[t+1]).statistic for t in range(len(scores))]
    results["ic_252x1000"] = measure(lambda:rm.rank_ic(scores,levels,1,5),
                                     "max absolute vs Spearman",lambda v:max(abs(np.asarray(v["ic"])-expected_ic)))
    n = 25
    cov = np.diag(np.linspace(.01,.05,n))
    optimal = 1/np.diag(cov)
    optimal /= optimal.sum()
    results["rebalance_25"] = measure(
        lambda:rm.constrained_rebalance(np.zeros(n),cov,np.ones(n)/n,np.full(n,.2),np.zeros(n),.8),
        "max absolute vs inverse variance",lambda v:max(abs(v["weights"]-optimal)))
    return dict(seed=148,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                platform=platform.platform(),processor=platform.processor(),results=results)


if __name__ == "__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))

