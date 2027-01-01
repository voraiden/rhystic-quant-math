# Constrained rebalancing

Status: draft. Synthetic analytical example. Aiden Yeung maintains Rhystic Math. OpenAI Codex assisted with implementation and tests.

## Objective and conventions

Choose nonnegative weights summing to one. Asset caps apply after the trade. Let $w_0$ be current weights, $C$ a symmetric positive semidefinite covariance, $\mu$ expected simple returns for the same horizon, $c$ per-side proportional cost rates, $u$ the one-way turnover limit and $\gamma>0$ risk aversion.

$$
\min_{w,t}\quad \tfrac{\gamma}{2}w^TCw-\mu^Tw+c^Tt
$$

Require $t_i\ge |w_i-w_{0i}|$ and $\sum t_i\le2u$. This is a convex quadratic program. Since each cost is nonnegative, replacing any slack trade variable by the absolute trade cannot worsen the solution. Under the unit budget, forced sales total at least $\sum_i\max(w_{0i}-cap_i,0)$. If this exceeds $u$ or caps sum to less than one, the rebalance is infeasible.

The linear minimization of $\nabla f(x)^Tz$ over feasible $z$ gives an a posteriori gap $\nabla f(x)^T(x-z)$ for candidate $x=(w,t)$. Convexity bounds excess objective by this gap. The reported estimate uses a numerical linear program and assumes feasibility to solver tolerance. Reject a scaled gap above $10^{-6}$ or a budget error above $10^{-9}$. Singular covariance can yield several optimal portfolios. A common forecast offset has no effect.

## Evidence and limits

Run `python examples/rebalance.py`. With equal initial weights, independent assets of variance 0.1 and expected return difference 0.1, tilt $d$ toward asset one to maximize $0.1d-0.1d^2-2c|d|$ within the turnover budget of 0.2. For per-side rates 0%, 1%, 4% and 6%, optimal tilts are 0.2, 0.2, 0.1 and 0. No performance inference follows from these assumed forecasts.

The Python and JSON calls share one implementation. Tests compare against a clipped analytic solution and an independently enumerated simplex with singular covariance. This dense solver is limited to 100 assets. Costs reduce reported returns and require a separate cash reserve. No fill, timing, tax, nonlinear impact or parameter uncertainty model is implicit.

See [Palomar on portfolio constraints](https://portfoliooptimizationbook.com/book/6.2-portfolio-constraints.html), [Boyd and Vandenberghe](https://web.stanford.edu/~boyd/cvxbook/) and [SciPy SLSQP](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html).
