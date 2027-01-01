"""Seeded synthetic risk-parity benchmark. Run python -m benchmarks.parity."""
import json
import os
import platform
import statistics
import time
import tracemalloc
import numpy as np
import rhystic_math as rm


def measure(n: int) -> dict:
    rng = np.random.default_rng(1952)
    factors = rng.normal(size=(n, 4))
    cov = np.eye(n) + factors @ factors.T / 4
    rm.risk_parity_weights(cov)
    durations = []
    for _ in range(5):
        start = time.perf_counter()
        w = np.array(rm.risk_parity_weights(cov))
        durations.append(time.perf_counter() - start)
    tracemalloc.start()
    rm.risk_parity_weights(cov)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    actual = w * (cov @ w) / (w @ cov @ w)
    return dict(assets=n, median_ms=statistics.median(durations)*1000,
                peak_traced_bytes=peak, max_share_error=float(max(abs(actual-1/n))))


if __name__ == "__main__":
    print(json.dumps(dict(python=platform.python_version(), numpy=np.__version__,
                          platform=platform.platform(), processor=platform.processor(),
                          logical_processors=os.cpu_count(),
                          measurements=[measure(n) for n in (8, 32, 128)]), indent=2))
