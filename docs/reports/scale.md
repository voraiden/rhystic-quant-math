# Portfolio scaling · reproduced on synthetic inputs

Two equal gross positions of 1e308 overflowed the gross sum on df2d2b0. Squared positions near 1e-308 instead collapsed to zero variance. Scale each vector by its largest absolute entry and each covariance by its largest absolute entry before computing degree-zero statistics. Relative contributions have equal powers of each scale above and below the fraction. In the diversification ratio both terms scale by exposure times the square root of the covariance scale. Equal risk budgets are unchanged by a common rescaling of covariance. Never apply this substitution to a variance in physical units.

For coordinate descent, solve a x² + b x − c = 0 for positive diagonal a and budget c. For nonnegative b the equivalent positive root 2c/(sqrt(b²+4ac)+b) avoids cancellation. Use the direct positive root for negative b. See [Palomar, chapter 11](https://portfoliooptimizationbook.com/book/11.6-vanilla-convex-formulation.html).

The independent SciPy root check initially stalled on a product residual. Dividing each equation by its positive coordinate in log space gives C exp(y) − exp(−y) = 0. Check solver status and residual before comparing normalized weights. Tested 2, 8 and 32 assets, nine scale combinations, and negative contributions. Near-singular matrices remain outside the solver domain.

Run `python -m benchmarks.parity`. [Windows sample](../../benchmarks/parity-windows.json) records five-run medians after warming, Python-traced peak allocations excluding untracked native buffers, and worst absolute contribution error. No market data or profitability claims.

## Budget-constrained allocations

At 8ab0f55 the minimum variance solve returned two zero weights with covariance 1e-308 I. Equal expected returns of one and covariance 1e-20 I also gave two zero weights under the unit-budget mean-variance solver. Both exact allocations are half and half.

Write b as the normalized inverse covariance times ones, and z as inverse covariance times the vector of returns relative to the first asset. Then w = b + (z − b sum(z))/gamma. Common expected returns vanish on the feasible hyperplane and the second term is self-financing. Scale both the covariance and the relative returns before solving. Check the unit sum with compensated summation. If leverage makes the budget unrepresentable, raise an error. Tests include diagonal analytical solutions, common shifts and equality of the objective gradient components.
