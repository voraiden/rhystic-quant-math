"""Fixed synthetic design edfcdd4. Run with the editable package installed."""
import json
import math
import platform
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import norm

from rhystic_math import rank_ic


def simulate() -> list[dict]:
    rng = np.random.default_rng(137)
    n, assets, phi = 512, 64, .7
    states = rng.normal(size=(n+7, assets))
    for i in range(1,len(states)):
        states[i] = phi*states[i-1] + math.sqrt(1-phi**2)*states[i]
    noise = .01*rng.normal(size=states.shape)
    z = norm.isf(.05/16)
    rows = []
    for coefficient in (0., .001):
        returns = noise + coefficient*states
        # Two baseline prices. The first simulated return goes from 1 to 2.
        prices = np.vstack((np.ones((2,assets)), np.exp(np.cumsum(returns, axis=0))))
        for delay in (1, 2, 4, 8):
            result = rank_ic(states[:n], prices[:n+delay+1], 1, 10, delay)
            rho = phi**(delay-1)*coefficient/math.hypot(.01,coefficient)
            target = 6/math.pi*math.asin(rho/2)
            estimate, se = result["mean_ic"], result["hac_se"]
            width = float(z*se)
            rows.append(dict(coefficient=coefficient, delay=delay, population=target,
                             estimate=estimate, hac_se=se, interval=[estimate-width,estimate+width],
                             flagged=abs(estimate-target)>width))
    return rows


if __name__ == "__main__":
    results = dict(seed=137, design="edfcdd4", python=platform.python_version(),
                   numpy=np.__version__, scipy=scipy.__version__, rows=simulate())
    Path(__file__).with_name("results.json").write_text(json.dumps(results, allow_nan=False, indent=2)+"\n",
                                                       encoding="utf8")
    for r in results["rows"]:
        print(r["coefficient"], r["delay"], round(r["population"],5), round(r["estimate"],5),
              [round(x,5) for x in r["interval"]], r["flagged"])
