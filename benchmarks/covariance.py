"""Seeded shrinkage study. Compare the sample and regularized estimates with known covariance."""
import json
import platform
import statistics
import time
import tracemalloc

import numpy as np
from sklearn.covariance import LedoitWolf
import rhystic_math as rm


def case(n: int, assets: int, factors: int) -> dict:
    rng = np.random.default_rng(821)
    load = rng.normal(size=(assets,factors)) / np.sqrt(factors)
    truth = load@load.T + np.eye(assets)
    x = rng.normal(size=(n, factors))@load.T + rng.normal(size=(n, assets))
    reference = LedoitWolf().fit(x)
    elapsed = []
    for _ in range(5):
        start = time.perf_counter()
        c, delta = rm.ledoit_wolf_covariance(x)
        elapsed.append(time.perf_counter() - start)
    tracemalloc.start()
    rm.ledoit_wolf_covariance(x)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    sample = np.cov(x, rowvar=False, ddof=0)
    return dict(n=n, assets=assets, factors=factors, intensity=delta,
                sample_error=float(np.linalg.norm(sample-truth)/np.linalg.norm(truth)),
                shrunk_error=float(np.linalg.norm(c-truth)/np.linalg.norm(truth)),
                max_reference_difference=float(np.max(abs(c-reference.covariance_))),
                peak_traced_bytes=peak, median_ms=statistics.median(elapsed)*1000)


if __name__ == "__main__":
    print(json.dumps(dict(seed=821, processor=platform.processor(), python=platform.python_version(),
                          numpy=np.__version__, system=platform.platform(),
                          cases=[case(n, a, 6) for n,a in [(250,32),(100,256),(500,512)]]),indent=2))
