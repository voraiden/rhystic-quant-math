# Portfolio scaling · reproduced on synthetic inputs

Two equal gross positions of 1e308 overflowed the gross sum on df2d2b0. Squared positions near 1e-308 instead collapsed to zero variance. Scale each vector by its largest absolute entry and each covariance by its largest absolute entry before computing degree-zero statistics. Relative contributions have equal powers of each scale above and below the fraction. In the diversification ratio both terms scale by exposure times the square root of the covariance scale. Equal risk budgets are unchanged by a common rescaling of covariance. Never apply this substitution to a variance in physical units.

For coordinate descent, solve a x² + b x − c = 0 for positive diagonal a and budget c. For nonnegative b the equivalent positive root 2c/(sqrt(b²+4ac)+b) avoids cancellation. Use the direct positive root for negative b. See [Palomar, chapter 11](https://portfoliooptimizationbook.com/book/11.6-vanilla-convex-formulation.html).

The independent SciPy root check initially stalled on a product residual. Dividing each equation by its positive coordinate in log space gives C exp(y) − exp(−y) = 0. Check solver status and residual before comparing normalized weights. Tested 2, 8 and 32 assets, nine scale combinations, and negative contributions. Near-singular matrices remain outside the solver domain.

Run `python -m benchmarks.parity`. [Windows sample](../../benchmarks/parity-windows.json) records five-run medians after warming, Python-traced peak allocations excluding untracked native buffers, and worst absolute contribution error. No market data or profitability claims.
