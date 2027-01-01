![Division II: Mathematical Methods](../../assets/brand/divisions/mathematical-methods.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Mathematical Methods

# II. Mathematical Methods

The linear algebra and calculus that estimation and optimisation depend on.

Module: `rhystic_math.mathematical_methods`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `condition_number` | kappa = lambda_max / lambda_min of a symmetric matrix. |
| `covariance_from_vols_corr` | Build Sigma from volatilities and a correlation matrix: D R D. |
| `covariance_matrix` | Sample covariance matrix of asset returns. |
| `eigen_decomposition` | Eigenvalues (descending) and eigenvectors (columns) of a symmetric matrix. |
| `equality_constrained_quadratic` | Minimize 0.5 x'Qx - c'x subject to A x = b by solving the KKT system. |
| `gd_converges` | True if gradient descent converges on L = 0.5*curvature*theta^2. |
| `gradient_descent` | Plain gradient descent: theta <- theta - lr * grad(theta). |
| `is_positive_semidefinite` | True if the symmetric matrix has no eigenvalue below -tol. |
| `jensen_gap` | E[f(X)] - f(E[X]) over samples. Non-negative for convex f. |
| `lagrange_max_product` | Maximize x*y subject to x + y = total. |
| `max_stable_learning_rate` | Largest lr for which descent converges on a quadratic with Hessian = curvature: 2/curvature. |
| `pca_components` | Top-k principal components: (shares, loadings). |
| `pca_explained_variance` | Share of total variance of each principal component: lambda_k / sum(lambda). |
| `sqrt_taylor` | Estimate sqrt(n) by Taylor expansion around a nearby point base**2. |
| `taylor_approx` | Second-order Taylor: f(x+h) ~ f(x) + f'(x) h + 0.5 f''(x) h^2. |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### II.1 Covariance matrix

$$
\Sigma_{ij} = \mathrm{Cov}(r_i, r_j)
$$

**Meaning.** A table of how every pair of assets moves together. The diagonal holds the variances. The off-diagonal cells hold how two assets move together.

**Application.** It is the input to every portfolio and risk model. A bad Σ gives bad weights and bad risk numbers.

Step by step: stack your returns as a table with one row per day and one column per asset. Subtract each column's mean. Multiply the table by its own transpose. Divide by T - 1.

**Check your understanding.** Why must Σ be positive semi-definite?

<details><summary>Show answer</summary>

For any weights w, the number wᵀΣw is the variance of a portfolio. A variance cannot be negative. So wᵀΣw ≥ 0 for every w, and that is exactly the definition of positive semi-definite. Same thing in eigenvalues: all eigenvalues of Σ are ≥ 0. A "covariance matrix" with a negative eigenvalue would let you build a portfolio with negative risk.

</details>

**Code**

```python
import numpy as np
from rhystic_math import covariance_matrix, is_positive_semidefinite

returns = np.random.default_rng(2).normal(size=(50, 6))   # 50 days, 6 assets
sigma = covariance_matrix(returns)
print(sigma.shape)                    # (6, 6)
print(is_positive_semidefinite(sigma))  # True
```

<sub>Adapted from upstream note 3.1.</sub>

### II.2 Eigenvalues and PCA

$$
\Sigma = Q \Lambda Q^\top, \qquad \text{share}_k = \frac{\lambda_k}{\sum_i \lambda_i}
$$

**Meaning.** Find the few hidden drivers behind many series. Each eigenvector is one driver. Its eigenvalue says how much variance it explains.

**Application.** The first component of stocks is roughly the market. For yield curves the first three are level, slope and curvature. You can hedge or trade these few drivers instead of hundreds of series.

Step by step with 10 stocks where every pair has correlation 0.5:

1. The biggest eigenvalue is λ₁ = 1 + (10 - 1) × 0.5 = 5.5.
2. The sum of all eigenvalues is the trace, which is 10.
3. Share = 5.5 / 10 = 55%.
4. The matching eigenvector has the same weight on every stock. That is the "market".

**Check your understanding.** What does the first principal component of a stock universe mean?

<details><summary>Show answer</summary>

It is the direction in which the stocks move together the most. In a stock universe all loadings usually have the same sign, so it is an equal-ish weighted basket: the market factor. Its share is the fraction of total variance that one "market" number explains. With 10 stocks at ρ = 0.5 it is 5.5 / 10 = 55%. The later components are spread, sector and style bets, and they are orthogonal to the first.

</details>

**Code**

```python
import numpy as np
from rhystic_math import pca_components

n = 10
corr = np.full((n, n), 0.5) + 0.5 * np.eye(n)
shares, loadings = pca_components(corr, k=1)
print(round(float(shares[0]), 2))   # 0.55
```

<sub>Adapted from upstream note 3.3.</sub>

### II.3 Inverse and conditioning

$$
\kappa = \frac{\lambda_{\max}}{\lambda_{\min}}
$$

**Meaning.** A large κ means Σ⁻¹ blows up small errors. Noise in the data gets multiplied by about κ.

**Application.** It explains why raw optimizer weights explode on noisy data. Check κ before you trust any optimizer output.

Step by step: two assets with correlation 0.99 and unit variance.

1. Eigenvalues are 1 + 0.99 = 1.99 and 1 - 0.99 = 0.01.
2. κ = 1.99 / 0.01 = 199.
3. A 1% error in the inputs can become about a 199% error in the weights.

**Check your understanding.** Why is your optimizer unstable with 500 assets?

<details><summary>Show answer</summary>

Because with N = 500 and, say, T = 250 days, the sample Σ has rank at most T - 1 = 249. It has at least 251 eigenvalues equal to zero, so κ is infinite and Σ cannot be inverted. Even with T slightly above N, the smallest eigenvalues are tiny and noisy, so κ is huge. The optimizer needs Σ⁻¹, and it puts big long and short positions on exactly the directions that are only noise. Fix: more data, fewer assets, a factor model, or shrinkage (3.5).

</details>

**Code**

```python
from rhystic_math import condition_number, min_variance_weights

sigma = [[1, 0.99], [0.99, 1]]
print(round(condition_number(sigma), 1))   # 199.0

nasty = [[0.04, 0.0419], [0.0419, 0.0441]]
print(min_variance_weights(nasty).round(1))  # [ 7.3 -6.3]
```

<sub>Adapted from upstream note 3.4.</sub>

### II.4 Taylor expansion

$$f(x+h) \approx f(x) + f'(x)\ h + \tfrac{1}{2} f''(x)\ h^2$$

**Meaning.** Approximate any smooth function near a point.

**Application.** Option P&L is approximately Δ·dS + ½Γ·dS² + Θ·dt. Example with Δ = 0.5, Γ = 0.1, Θ = -0.02 per day, a move dS = 2 and one day passing:
1. Delta part: 0.5 × 2 = 1.0
2. Gamma part: ½ × 0.1 × 2² = 0.2
3. Theta part: -0.02 × 1 = -0.02
4. Total: 1.0 + 0.2 - 0.02 = 1.18

**Check your understanding.** Estimate √101 in your head.

<details><summary>Show answer</summary>

About 10.05. Take f(x) = √x at x = 100. Then f = 10, f′ = 1/(2·10) = 0.05, h = 1.
f(101) ≈ 10 + 0.05 × 1 = 10.05. The second term, ½ × (-1/4000) × 1, is -0.000125, so 10.049875. True value: 10.0498756.
</details>

**Code**
```python
from rhystic_math import sqrt_taylor, option_pnl_taylor

print(round(sqrt_taylor(101, 10), 2))              # 10.05
print(option_pnl_taylor(0.5, 0.1, -0.02, 2.0, 1))  # 1.18
```

<sub>Adapted from upstream note 4.1.</sub>

### II.5 Gradient descent

$$\theta \leftarrow \theta - \eta\ \nabla L(\theta)$$

**Meaning.** Step downhill on the error, again and again.

**Application.** This is how every machine-learning model is trained. A good signal model is only useful if the fit actually converges. Example: L = θ², so ∇L = 2θ. With η = 0.1 each step multiplies θ by 1 - 0.1 × 2 = 0.8. Start at 1: 0.8, 0.64, 0.512 and so on, toward 0.

**Check your understanding.** What happens if the learning rate η is too big?

<details><summary>Show answer</summary>

It diverges. On L = θ² each step multiplies θ by (1 - 2η). With η = 1.5 the factor is -2, so θ goes 1, -2, 4, -8, 16, -32: it jumps over the minimum and lands farther away each time. It converges only if |1 - 2η| < 1, that is 0 < η < 1. In general the limit is η < 2 / curvature.
</details>

**Code**
```python
from rhystic_math import gradient_descent, gd_converges

grad = lambda t: 2 * t                               # L = theta^2
print(gradient_descent(grad, [1.0], 1.5, 5))         # [-32.]  (diverging)
print(gd_converges(1.5, 2.0), gd_converges(0.1, 2.0))  # False True
```

<sub>Adapted from upstream note 4.2.</sub>

### II.6 Lagrange multipliers

$$\nabla f = \lambda\ \nabla g$$

**Meaning.** Optimize something under a constraint.

**Application.** Maximum return for a fixed risk or budget. Example: maximize xy with x + y = 10.
1. f = xy and g = x + y. Then ∇f = (y, x) and ∇g = (1, 1).
2. ∇f = λ∇g gives y = λ and x = λ, so x = y.
3. Constraint: 2x = 10, so x = y = 5.
4. Maximum: 5 × 5 = 25.

**Check your understanding.** Maximize xy with x + y = 10.

<details><summary>Show answer</summary>

25, at x = y = 5. Substitution gives the same result: xy = x(10 - x), derivative 10 - 2x = 0, so x = 5.
</details>

**Code**
```python
from rhystic_math import lagrange_max_product

x, y, best = lagrange_max_product(10)
print(x, y, best)   # 5.0 5.0 25.0
```

<sub>Adapted from upstream note 4.3.</sub>

### II.7 Convexity and Jensen

$$E[f(X)] \ge f(E[X]) \quad \text{for convex } f$$

**Meaning.** Averages of curved functions are not the function of the average.

**Application.** Volatility drag: growth ≈ mean - σ²/2. With a 10% mean and 20% volatility: 0.10 - 0.20²/2 = 0.10 - 0.02 = 0.08, about 8%. A strategy's arithmetic average overstates what your account actually compounds.

**Check your understanding.** +50% then -50%: where are you?

<details><summary>Show answer</summary>

Down 25%. 1.5 × 0.5 = 0.75. The average return is 0%, but the compounded result is -25%.
</details>

**Code**
```python
from rhystic_math import volatility_drag_growth, round_trip_return

print(round(volatility_drag_growth(0.10, 0.20), 2))  # 0.08
print(round(round_trip_return(0.5, -0.5), 2))        # -0.25
```

<sub>Adapted from upstream note 4.5.</sub>
