"""Study 003: allocation rules when the covariance matrix has to be estimated."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import figure, np, plt, publish, table, ticks  # noqa: E402

import rhystic_math as rm  # noqa: E402

SEED = 3
N = 20
WINDOWS = [30, 60, 120, 500]
REPEATS = 200
METHODS = ["equal weight", "min variance (sample)", "min variance (Ledoit-Wolf)", "risk parity (sample)"]
FINDINGS = [
    'Sample minimum variance with 30 observations of 20 assets realised 24.4% true volatility, far worse than equal weight (16.2%), with gross exposure 3.55.',
    'Ledoit-Wolf shrinkage cut that to 16.1% and turnover from 4.57 to 1.46.',
    'At 30 observations risk parity was lowest (15.8%). From 60 observations Ledoit-Wolf minimum variance was lowest.',
    'Risk parity and equal weight barely improved with more data: they are stable but stay above the attainable 14.0%.',
    'By 500 observations sample and shrunk minimum variance were nearly the same.',
]
rng = np.random.default_rng(SEED)

loadings = np.column_stack([rng.uniform(0.6, 1.4, N), rng.normal(0, 0.5, N)])
TRUE = loadings @ np.diag([0.010**2, 0.005**2]) @ loadings.T + np.diag(rng.uniform(0.008, 0.02, N) ** 2)
chol = np.linalg.cholesky(TRUE)


def draw(n):
    return rng.standard_normal((n, N)) @ chol.T


def weights(method, sample):
    if method == "equal weight":
        return np.full(N, 1 / N)
    cov = np.cov(sample, rowvar=False)
    if method == "min variance (sample)":
        return rm.min_variance_weights(cov)
    if method == "min variance (Ledoit-Wolf)":
        return rm.min_variance_weights(rm.ledoit_wolf_covariance(sample)[0])
    return np.asarray(rm.risk_parity_weights(cov))


def annual_vol(w):
    return float(np.sqrt(w @ TRUE @ w * 252))


optimum = annual_vol(rm.min_variance_weights(TRUE))
results, rows = {}, []
for window in WINDOWS:
    stats = {m: [] for m in METHODS}
    for _ in range(REPEATS):
        first, second = draw(window), draw(window)
        for m in METHODS:
            w = weights(m, first)
            stats[m].append((annual_vol(w), float(np.abs(w).sum()), float(rm.effective_number_of_assets(w)),
                             float(np.abs(weights(m, second) - w).sum())))
    for m in METHODS:
        vol, gross, breadth, turnover = np.mean(stats[m], axis=0)
        results[f"{m}|{window}"] = {"vol": vol, "gross": gross, "effective_assets": breadth, "turnover": turnover}
        rows.append((window, m, f"{vol:.2%}", f"{gross:.2f}", f"{breadth:.1f}", f"{turnover:.2f}"))

here = Path(__file__).parent
fig, (a, b) = plt.subplots(1, 2)
for m in METHODS:
    a.semilogx(WINDOWS, [results[f"{m}|{w}"]["vol"] * 100 for w in WINDOWS], marker="o", label=m)
    b.loglog(WINDOWS, [max(results[f"{m}|{w}"]["turnover"], 1e-3) for w in WINDOWS], marker="o", label=m)
a.axhline(optimum * 100, color="#C4CCD8", linewidth=1, linestyle=":")
a.set(title="True volatility of the portfolio", xlabel="estimation window (days)", ylabel="annualised, %")
b.set(title="Weight change between samples", xlabel="estimation window (days)", ylabel="sum of absolute changes")
a.legend(fontsize=8)
ticks(a, WINDOWS)
ticks(b, WINDOWS)

publish(
    __file__, title="003. Portfolio robustness under covariance estimation error",
    question="Which allocation rules keep risk low and weights stable when covariance is estimated from data?",
    hypothesis="Sample minimum variance is unstable and worst for short windows; shrinkage helps; equal weight "
               "and risk parity are stable but above the attainable minimum.",
    assumptions=[f"{N} assets, a stationary two-factor covariance that is known to the experiment only.",
                 "Gaussian daily returns; no expected-return estimation; shorting allowed in minimum variance."],
    seed=SEED,
    methodology=f"For each window, {REPEATS} repetitions: estimate weights from one sample and evaluate their "
                "volatility with the true covariance (the exact out-of-sample risk in this model). Turnover is the "
                "weight change when re-estimated on a second independent sample. Gross is the sum of absolute weights.",
    tables=[f"Best attainable annualised volatility (true covariance): {optimum:.2%}. Equal-weight turnover is zero "
            "and is drawn at 0.001 on the log axis.",
            table(["Window", "Method", "True volatility", "Gross", "Effective assets", "Turnover"], rows)],
    figures=[figure(fig, here, "robustness.png")],
    findings=FINDINGS,
    limitations=["A factor model with a stationary covariance favours estimation; real covariances drift.",
                 "Turnover between independent samples overstates rebalancing turnover of overlapping windows.",
                 "No transaction costs, constraints or expected returns."],
    results={"optimum_vol": optimum, "cells": results},
)
