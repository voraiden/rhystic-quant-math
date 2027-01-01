# Selection and detection power

Status: draft. Synthetic Gaussian model only. No market observations.

## Prespecified design

Does a one-sided deflated Sharpe score above 0.95 reject fewer nulls and detect fewer true alternatives than a naive probabilistic Sharpe score above 0.95 after selecting the highest observed Sharpe? Expect both effects for 10 and 100 independent trials. Include one trial as a control. Compare with exact family-wise control at 5%. Report all variants without optimizing any threshold.

Use 252 independent returns per trial, unit standard deviation, zero risk-free rate, known normal moments and sample standard deviation with one degree of freedom removed. Under the alternative one strategy has per-period Sharpe 0.15. The others have zero. Use the exact null dispersion of sample Sharpes, sqrt((T−1)/(T−3)/T), as an oracle input. No estimated dispersion or correlated trials. Power means rejecting the global null, which does not establish identification of the skilled strategy.

Compute each critical sample Sharpe by solving for the score threshold. Under the Gaussian model sqrt(T) times sample Sharpe has a noncentral Student distribution with T−1 degrees of freedom and noncentrality sqrt(T) times true Sharpe. Multiply independent CDFs to obtain the probability that all trials stay below threshold. Compare with 20,000 seeded simulations per design using direct draws of the normal mean and independent chi-square sample variance. Report Wilson intervals and flag discrepancies over five Monte Carlo standard errors with a one-count floor. Seed 1952. The 18 cells are descriptive calibration diagnostics.

Sources include [Bailey and López de Prado](https://doi.org/10.3905/jpm.2014.40.5.094) and [SciPy noncentral t](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.nct.html). Run the adjacent script with an installed development checkout.

## Results

| Independent trials | Null PSR | Null DSR | Null Šidák | Alternative PSR | Alternative DSR | Alternative Šidák |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 4.98% | 4.98% | 5.00% | 76.68% | 76.68% | 76.73% |
| 10 | 40.02% | 0.66% | 5.00% | 85.28% | 20.17% | 44.60% |
| 100 | 99.40% | 0.17% | 5.00% | 99.85% | 3.75% | 21.75% |

The table gives model probabilities. [All 18 simulated estimates, intervals and thresholds](results.json) passed the prespecified simulation discrepancy check. At 100 trials the unadjusted score almost always rejects even under the null. The deflated score sharply reduces false positives but also misses most alternatives. The three rules have different actual sizes, so these power differences cannot establish superiority at equal size. Šidák calibration depends on independence. This study does not establish performance on correlated strategies or market returns.
