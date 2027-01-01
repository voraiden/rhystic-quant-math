"""Synthetic selection calibration. Design fixed at 51051b5."""
import json
import math
import platform
from pathlib import Path
import numpy as np
import scipy
from scipy import optimize, stats
import rhystic_math as rm


def experiment(seed: int = 1952, reps: int = 20_000) -> list[dict]:
    rng = np.random.default_rng(seed)
    rows = []
    n = 252
    df = n - 1
    scale = math.sqrt(n)
    dispersion = math.sqrt(df/(df-2)/n)
    for k in (1, 10, 100):
        thresholds = {
            "PSR": optimize.brentq(lambda s: rm.probabilistic_sharpe_ratio(s, 0, n)-.95, 0, 1),
            "DSR": optimize.brentq(lambda s: rm.deflated_sharpe_ratio(s, k, dispersion, n)-.95, 0, 1),
            "Sidak": stats.t.isf(-math.expm1(math.log(.95)/k), df)/scale,
        }
        means = rng.normal(size=(reps, k))/scale
        sd = np.sqrt(rng.chisquare(df, size=(reps, k))/df)
        for true in (0., .15):
            draws = means.copy()
            draws[:, 0] += true
            best = np.max(draws/sd, axis=1)
            for name, cutoff in thresholds.items():
                x = scale * cutoff
                p = -math.expm1((k-1)*stats.t.logcdf(x, df) + stats.nct.logcdf(x, df, true*scale))
                hits = int(np.count_nonzero(best > cutoff))
                ci = stats.binomtest(hits, reps).proportion_ci(method="wilson")
                flag = abs(hits-reps*p) > 5*max(1, math.sqrt(reps*p*(1-p)))
                rows.append(dict(trials=k, true_sr=true, method=name, cutoff=float(cutoff),
                                 theoretical=p, simulation=hits/reps, wilson95=list(ci), flagged=flag))
    return rows


if __name__ == "__main__":
    report = dict(design="51051b5", seed=1952, replicates=20000, python=platform.python_version(),
                  numpy=np.__version__, scipy=scipy.__version__, rows=experiment())
    Path(__file__).with_name("results.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n",
                                                       encoding="utf8")
    for row in report["rows"]:
        print(row["trials"], row["true_sr"], row["method"], round(row["theoretical"], 6),
              round(row["simulation"], 6), row["flagged"])
