# Benchmarks and verification

| Report | Script | Status |
|---|---|---|
| [Black-Scholes prices](black-scholes-verification.md) | `verify_black_scholes.py` | Independently verified (AI-run) |

New reports use the [template](../docs/templates/experiment-report.md).

## Expected shortfall

Run `python -m benchmarks.historical_risk`. The [Windows sample](historical-risk-windows.json) records seven-run medians and traced allocations. Both methods consume identical seeded synthetic Student samples at 97.5% confidence. Partition isolates the worst observations without sorting all values. At one million observations it took 5.47 ms versus 17.53 ms for the sorted weighted reference. At 1,000 it was slightly slower. This compares two algorithms and includes validation overhead for the public method. It does not measure speedup over the previous release. Tracemalloc omits some native memory.
