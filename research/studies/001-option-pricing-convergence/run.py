"""Study 001: convergence of binomial and Monte Carlo prices to Black-Scholes."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _common import figure, np, plt, publish, table, ticks  # noqa: E402

import rhystic_math as rm  # noqa: E402

SEED = 1
ARGS = (100, 105, 0.04, 0.25, 1.0)
STEPS = [25, 50, 100, 200, 400, 800, 1600, 3200]
PATHS = [1_000, 4_000, 16_000, 64_000, 256_000]
REPEATS = 50
FINDINGS = [
    'The tree error changes sign from one step count to the next and steps x error stays within about 2.4 in size, so convergence is first order but not monotone (fitted slope -1.10). 3200 steps gave a larger error than 1600.',
    'Monte Carlo slopes were -0.51 plain and -0.47 antithetic, consistent with 1/sqrt(paths).',
    'Antithetic sampling lowered RMSE at every path count, by a variance ratio between 1.1 and 2.0. The spread of that ratio is mostly noise from using 50 seeds.',
    'For this one-dimensional European option the tree reached errors near 0.001 within milliseconds, while Monte Carlo RMSE was still about 0.03 at 256000 paths. That says nothing about path-dependent or high-dimensional payoffs.',
]

exact = rm.black_scholes_call(*ARGS)
tree, tree_rows = [], []
for n in STEPS:
    start = time.perf_counter()
    error = rm.binomial_option_price(*ARGS, steps=n) - exact
    tree.append(float(error))
    tree_rows.append((n, f"{error:+.6f}", f"{n * error:+.3f}", f"{1000 * (time.perf_counter() - start):.1f}"))

mc = {True: [], False: []}
mc_rows = []
for n in PATHS:
    row = [n]
    for antithetic in (False, True):
        errors = [rm.monte_carlo_option_price(*ARGS, n_paths=n, seed=SEED + k, antithetic=antithetic)["price"] - exact
                  for k in range(REPEATS)]
        rmse = float(np.sqrt(np.mean(np.square(errors))))
        mc[antithetic].append(rmse)
        row.append(f"{rmse:.5f}")
    row.append(f"{(mc[False][-1] / mc[True][-1]) ** 2:.2f}")
    mc_rows.append(row)


def slope(x, y):
    return float(np.polyfit(np.log(x), np.log(y), 1)[0])


slopes = {"binomial": slope(STEPS, np.abs(tree)), "monte_carlo_plain": slope(PATHS, mc[False]),
          "monte_carlo_antithetic": slope(PATHS, mc[True])}

here = Path(__file__).parent
fig, (a, b) = plt.subplots(1, 2)
a.loglog(STEPS, np.abs(tree), marker="o")
a.set(title="Binomial tree", xlabel="steps", ylabel="absolute price error")
b.loglog(PATHS, mc[False], marker="o", label="plain")
b.loglog(PATHS, mc[True], marker="o", label="antithetic")
b.set(title="Monte Carlo", xlabel="paths", ylabel="RMSE over 50 seeds")
b.legend()
ticks(a, STEPS[::2])
ticks(b, PATHS[::2])

publish(
    __file__, title="001. Option pricing convergence",
    question="How fast do a Cox-Ross-Rubinstein tree and Monte Carlo approach the Black-Scholes price?",
    hypothesis="Tree error falls about as 1/steps (with oscillation); Monte Carlo RMSE about as 1/sqrt(paths); "
               "antithetic sampling lowers the constant, not the rate.",
    assumptions=["European call, S=100, K=105, r=4%, volatility 25%, one year, no dividends.",
                 "Black-Scholes is the reference: all three methods share one model, so this tests numerics only."],
    seed=SEED,
    methodology=f"Tree with {STEPS[0]} to {STEPS[-1]} steps. Monte Carlo with {REPEATS} seeds per path count, "
                "reporting root mean square error. Slopes are least-squares fits on log-log axes.",
    tables=[f"Black-Scholes price: {exact:.6f}",
            table(["Steps", "Error", "Steps x error", "Run time (ms)"], tree_rows),
            table(["Paths", "RMSE plain", "RMSE antithetic", "Variance ratio"], mc_rows),
            table(["Method", "Fitted slope"], [(k, f"{v:.2f}") for k, v in slopes.items()])],
    figures=[figure(fig, here, "convergence.png")],
    findings=FINDINGS,
    limitations=["Run times vary between runs.", "One contract. Rates of convergence are typical, constants are not.",
                 "Run times are from one machine and one run.",
                 "Antithetic RMSE compares equal path counts, not equal run time."],
    results={"exact": float(exact), "steps": STEPS, "tree_error": tree, "paths": PATHS,
             "rmse_plain": mc[False], "rmse_antithetic": mc[True], "slopes": slopes},
)
