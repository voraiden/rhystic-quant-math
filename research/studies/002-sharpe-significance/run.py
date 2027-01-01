"""Study 002: how often skill-free strategies look significant."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import figure, np, plt, publish, table, ticks  # noqa: E402

import rhystic_math as rm  # noqa: E402

SEED = 2
ALPHA = 0.05
TRIALS = 4_000
LENGTHS = [20, 60, 252, 1260]
FINDINGS = [
    'With independent normal returns the iid test stayed near 5% from 60 observations up (6.5% at 20).',
    'Negative skew raised false positives to 9.8% at 20 observations; the effect faded with length.',
    'With autocorrelation 0.3 the iid test passed about 15% to 17% of skill-free series at every length. More data did not help.',
    'The Newey-West version brought that down to 6.0% at 1260 observations but over-rejected in short samples (15% at 20, 9% at 60), and for short independent data it was worse than the iid test. Part of the hypothesis was therefore wrong: it is not a free improvement.',
    'Choosing the best of 100 skill-free strategies gave a mean annualised Sharpe of 2.54, and PSR against zero passed it 99.8% of the time.',
    'The deflated Sharpe ratio passed none of the best-of-5, 20 or 100 selections in 500 repetitions each. That is far below 5%: with independent trials it is a conservative screen, and this study did not measure how often it also rejects real skill.',
]
rng = np.random.default_rng(SEED)


def noise(kind, size):
    """Zero-mean returns with no skill."""
    if kind == "normal":
        return rng.standard_normal(size)
    if kind == "student t(4)":
        return rng.standard_t(4, size) / np.sqrt(2)
    if kind == "negative skew":
        return 1.0 - rng.exponential(1.0, size)
    e = rng.standard_normal((size[0], size[1] + 100))       # AR(1), coefficient 0.3
    for t in range(1, e.shape[1]):
        e[:, t] += 0.3 * e[:, t - 1]
    return e[:, 100:] * np.sqrt(1 - 0.09)


def per_period_sharpe(x):
    return x.mean(axis=1) / x.std(axis=1, ddof=1)


rates, rows = {}, []
for kind in ("normal", "student t(4)", "negative skew", "autocorrelated"):
    for n in LENGTHS:
        x = noise(kind, (TRIALS, n))
        sr = per_period_sharpe(x)
        naive = float(np.mean([rm.sharpe_p_value(s, n) < ALPHA for s in sr]))
        adjusted = float(np.mean([abs(rm.sharpe_t_stat_autocorr(row)) > 1.959964 for row in x]))
        rates[f"{kind}|{n}"] = [naive, adjusted]
        rows.append((kind, n, f"{naive:.3f}", f"{adjusted:.3f}"))

# Best of N independent skill-free strategies over one year of daily returns
COUNTS = [1, 5, 20, 100]
REPEATS = 500
N_OBS = 252
selection, selection_rows = [], []
for count in COUNTS:
    psr_pass = dsr_pass = 0
    best = []
    for _ in range(REPEATS):
        sr = per_period_sharpe(rng.standard_normal((count, N_OBS)))
        top = float(sr.max())
        best.append(top)
        psr_pass += rm.probabilistic_sharpe_ratio(top, 0.0, N_OBS) > 1 - ALPHA
        spread = float(sr.std(ddof=1)) if count > 1 else 0.0
        dsr_pass += rm.deflated_sharpe_ratio(top, count, spread, N_OBS) > 1 - ALPHA
    annual = float(np.mean(best) * np.sqrt(252))
    row = {"trials": count, "mean_best_annual_sharpe": annual, "psr_pass": psr_pass / REPEATS,
           "dsr_pass": dsr_pass / REPEATS}
    selection.append(row)
    selection_rows.append((count, f"{annual:.2f}", f"{row['psr_pass']:.3f}", f"{row['dsr_pass']:.3f}"))

here = Path(__file__).parent
fig, (a, b) = plt.subplots(1, 2)
for kind in ("normal", "student t(4)", "negative skew", "autocorrelated"):
    a.semilogx(LENGTHS, [rates[f"{kind}|{n}"][0] for n in LENGTHS], marker="o", label=kind)
a.axhline(ALPHA, color="#C4CCD8", linewidth=1, linestyle=":")
a.set(title="False positive rate, iid test", xlabel="observations", ylabel="share with p < 0.05", ylim=(0, None))
a.legend()
b.plot(COUNTS, [r["psr_pass"] for r in selection], marker="o", label="PSR of the best")
b.plot(COUNTS, [r["dsr_pass"] for r in selection], marker="o", label="deflated SR of the best")
b.set(title="Picking the best of N", xlabel="strategies tried", ylabel="share passing 95%", xscale="log")
b.legend()
ticks(a, LENGTHS)
ticks(b, COUNTS)

publish(
    __file__, title="002. Statistical significance of trading performance",
    question="How often does a strategy with no skill pass a Sharpe significance test?",
    hypothesis="The iid test holds near 5% for long independent samples, is too lenient for short and "
               "autocorrelated ones, and selecting the best of many trials inflates passes unless deflated.",
    assumptions=["True mean return is zero in every simulation, so every pass is a false positive.",
                 "Strategies in the selection experiment are independent."],
    seed=SEED,
    methodology=f"{TRIALS} simulated series per cell; two-sided 5% test with `sharpe_p_value` (iid) and "
                f"`sharpe_t_stat_autocorr` (Newey-West). Selection: {REPEATS} repetitions of choosing the best "
                f"of N series of {N_OBS} observations, judged by PSR against zero and by the deflated Sharpe ratio. "
                "PSR and DSR assume normal moments here because the data are normal.",
    tables=[table(["Returns", "Observations", "iid test", "Newey-West test"], rows),
            table(["Strategies tried", "Mean best annualised Sharpe", "PSR passes", "DSR passes"], selection_rows)],
    figures=[figure(fig, here, "false-positives.png")],
    findings=FINDINGS,
    limitations=["Independent trials overstate the inflation that correlated parameter sweeps would produce.",
                 "Monte Carlo error on a rate near 0.05 is about 0.007 (4000 trials) and larger for selection.",
                 "One autocorrelation level; no volatility clustering."],
    results={"rates": rates, "selection": selection},
)
