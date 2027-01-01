# Benchmarks and verification

| Report | Script | Status |
|---|---|---|
| [Black-Scholes prices](black-scholes-verification.md) | `verify_black_scholes.py` | Independently verified (AI-run) |

New reports use the [template](../docs/templates/experiment-report.md).

## Expected shortfall

Run `python -m benchmarks.historical_risk`. The [Windows sample](historical-risk-windows.json) records seven-run medians and traced allocations. Both methods consume identical seeded synthetic Student samples at 97.5% confidence. Partition isolates the worst observations without sorting all values. At one million observations it took 5.47 ms versus 17.53 ms for the sorted weighted reference. At 1,000 it was slightly slower. This compares two algorithms and includes validation overhead for the public method. It does not measure speedup over the previous release. Tracemalloc omits some native memory.

## Shrinkage and scale

Run `python -m benchmarks.covariance`. [Before](covariance-before-windows.json) and [after](covariance-windows.json) refer to the same seed, input sizes, hardware and five-run medians. The earlier path rebuilt the Gram matrix and decomposed internally constructed matrices to check positive semidefiniteness. Reusing the scaled Gram matrix and nonnegative diagonal target reduced the 512-asset median from 136.78 to 8.33 ms. Tracemalloc peak fell from 14.6 to 10.4 MB. The maximum discrepancy against scikit-learn was 2.23e-15 or less. Public user-supplied covariance checks remain in place.

The population matrix in each synthetic case is the six-factor loading product plus identity. Shrinkage reduced relative Frobenius error in the 256-asset case and increased it for 32 and 512. Each case is a single draw. The computation assumes finite fourth moments and independent observations. There is no universal accuracy improvement.

[Ledoit and Wolf (2004)](https://doi.org/10.1016/S0047-259X(03)00096-4) supply the scaled identity estimator. The ratio of fourth-order quantities is invariant to a common power of two. Scaling before forming the Gram matrix and restoring physical covariance units afterward protects the calculation. The sum of all pairwise squared-entry products equals the sum of squared row norms raised to the second power. This avoids a second dense matrix product. Tests use [scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.covariance.LedoitWolf.html) at ordinary scale and analytical scaling laws for extreme units.

## Workload checks

Run `python -m benchmarks.workloads`. [Windows measurements](workloads-windows.json) include five warm-run medians, separate peak traced allocations, seed, environment and absolute or relative errors. Preparation and reference calculations are outside timing. A single Monte Carlo discrepancy is expressed in estimated standard errors. It cannot establish confidence-interval coverage.

| Synthetic task | Median ms | Accuracy measure |
|---|---:|---|
| 128-dimensional eigensystem | 2.67 | 2.07e-15 relative reconstruction error |
| 1,000 rolling sample errors over 63 observations | 14.32 | Exact agreement with vectorized reference on this sample |
| 10,000 call prices | 0.82 | 2.49e-14 maximum error on 20 integrated payoffs |
| 200,000 simulated paths | 2.36 | 0.395 standard errors from quadrature |
| 252 dates and 1,000 assets | 48.58 | 2.78e-17 maximum IC discrepancy |
| 25-asset constrained rebalance | 8.31 | 2.66e-7 maximum weight error versus inverse variance |

The first rank comparator used subtraction on Python lists. The recorded run uses a NumPy vector and the same SciPy reference. Results are machine-specific and include public validation overhead.
