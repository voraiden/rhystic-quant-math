"""Study 004: bias and variance of close-to-close and range volatility estimators."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import figure, np, plt, publish, table, ticks  # noqa: E402

import rhystic_math as rm  # noqa: E402

SEED = 4
SIGMA = 0.20
DAYS = 22
REPEATS = 2000
STEPS = [13, 78, 390, 4680]
NAMES = ["close-to-close", "Parkinson", "Garman-Klass", "Rogers-Satchell"]
FINDINGS = [
    'All three range estimators were biased low, severely with coarse sampling (variance -31% to -44% at 13 observations per day) and mildly at 4680 (-2% to -3%).',
    'Their variance was 5 to 13 times lower than close-to-close. Garman-Klass was the most efficient here.',
    'A 100% annual drift pushed the zero-mean close-to-close estimate up (+10.5%). Rogers-Satchell hardly moved (-9.4% to -9.7%). Parkinson and Garman-Klass moved upward, which in this case offset part of their sampling bias rather than making them look worse.',
    'With 30% of variance overnight the range estimators were about 35% low. Their high efficiency in that case is worthless because they measure the wrong quantity.',
]
rng = np.random.default_rng(SEED)


def bars(steps, drift, gap_share, reps):
    """Daily OHLC from a log-price random walk; gap_share of daily variance happens overnight."""
    day_var = SIGMA**2 / 252
    step_sd = np.sqrt(day_var * (1 - gap_share) / steps)
    for _ in range(reps):
        gaps = rng.normal(0, np.sqrt(day_var * gap_share), DAYS)
        intraday = np.cumsum(rng.normal(drift / 252 / steps, step_sd, (DAYS, steps)), axis=1)
        path = np.concatenate([np.zeros((DAYS, 1)), intraday], axis=1)
        opens = np.cumsum(gaps + np.concatenate([[0.0], path[:-1, -1]]))
        log_path = path + opens[:, None]
        o, c = np.exp(log_path[:, 0]), np.exp(log_path[:, -1])
        h, low = np.exp(log_path.max(axis=1)), np.exp(log_path.min(axis=1))
        returns = np.diff(np.concatenate([[0.0], log_path[:, -1]]))
        yield [rm.realized_volatility(returns), rm.parkinson_volatility(h, low),
               rm.garman_klass_volatility(o, h, low, c), rm.rogers_satchell_volatility(o, h, low, c)]


def summary(steps, drift=0.0, gap=0.0, reps=REPEATS):
    est = np.array(list(bars(steps, drift, gap, reps)))
    variance = est**2
    return {name: {"mean_vol": float(est[:, i].mean()), "variance_bias": float(variance[:, i].mean() / SIGMA**2 - 1),
                   "efficiency": float(variance[:, 0].var() / variance[:, i].var())}
            for i, name in enumerate(NAMES)}


sampling = {n: summary(n, reps=REPEATS if n < 1000 else 500) for n in STEPS}
stress = {"base": sampling[390], "drift 100% per year": summary(390, drift=1.0),
          "30% of variance overnight": summary(390, gap=0.3)}


def rows(cells):
    return [(key, name, f"{v['mean_vol']:.4f}", f"{v['variance_bias']:+.1%}", f"{v['efficiency']:.2f}")
            for key, block in cells.items() for name, v in block.items()]


here = Path(__file__).parent
fig, a = plt.subplots()
for name in NAMES:
    a.semilogx(STEPS, [sampling[n][name]["variance_bias"] * 100 for n in STEPS], marker="o", label=name)
a.set(title="Variance bias against intraday sampling", xlabel="price observations per day", ylabel="bias, %")
a.legend()
ticks(a, STEPS)

header = ["Case", "Estimator", "Mean volatility", "Variance bias", "Efficiency vs close-to-close"]
publish(
    __file__, title="004. Volatility estimation from daily bars",
    question="How biased and how noisy are four daily-bar volatility estimators, and what breaks them?",
    hypothesis="Range estimators are far more efficient but biased low with coarse sampling; drift biases "
               "Parkinson and Garman-Klass but not Rogers-Satchell; overnight gaps bias all range estimators low.",
    assumptions=[f"Gaussian log-price random walk, true annual volatility {SIGMA:.0%}, constant within the sample.",
                 f"{DAYS} daily bars per estimate. High and low come from the observed points only."],
    seed=SEED,
    methodology=f"{REPEATS} simulated months per case (500 for 4680 observations per day). Bias and efficiency are "
                "computed for variance (volatility squared). Efficiency is the variance of the close-to-close "
                "estimate divided by that of the estimator.",
    tables=["### Sampling frequency (no drift, no gaps)\n" + table(header, rows(
                {f"{n} per day": sampling[n] for n in STEPS})),
            "### Broken assumptions (390 per day)\n" + table(header, rows(stress))],
    figures=[figure(fig, here, "bias.png")],
    findings=FINDINGS,
    limitations=["No microstructure noise, jumps or volatility clustering; real ranges behave worse.",
                 "`realized_volatility` assumes zero mean, so drift also enters the close-to-close estimate.",
                 "Efficiency figures depend on the 22-day sample."],
    results={"sampling": sampling, "stress": stress},
)
