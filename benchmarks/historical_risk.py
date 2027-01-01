"""Compare historical ES with an independent sorted weighted average."""
import json
import platform
import statistics
import time
import tracemalloc

import numpy as np
import rhystic_math as rm


def reference(x, c):
    ordered = np.sort(x)
    n = (1-c) * len(x)
    w = np.clip(n-np.arange(len(x)), 0, 1)
    return -np.average(ordered, weights=w)


def run():
    rng = np.random.default_rng(721)
    results = []
    for size in (1000, 100000, 1000000):
        x = rng.standard_t(4, size) / 100
        row = {"size": size}
        expected = reference(x, .975)
        for name, fn in (("sorted_weighted",reference),("partition",rm.historical_expected_shortfall)):
            times = []
            for _ in range(7):
                t = time.perf_counter()
                estimate = fn(x,.975)
                times.append((time.perf_counter()-t)*1000)
            tracemalloc.start()
            fn(x,.975)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            row[name] = dict(median_ms=statistics.median(times),peak_traced_bytes=peak,
                             error=float(abs(expected-estimate)))
        results.append(row)
    return dict(processor=platform.processor(), platform=platform.platform(),
                python=platform.python_version(), numpy=np.__version__, results=results)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
