![Division VI: Portfolio Science](../../assets/brand/divisions/portfolio-science.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Portfolio Science

# VI. Portfolio Science

How to combine and size positions when the inputs are estimated with error.

Module: `rhystic_math.portfolio_science`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `annualize_sharpe` | SR_year = SR_period * sqrt(periods per year). |
| `constant_correlation_target` | Target F: same variances as S, every pair has the average correlation. |
| `constrained_rebalance` | Maximize expected return less variance penalty and proportional trading costs. |
| `diversification_ratio` | Weighted average volatility divided by portfolio volatility (Choueifaty). Long-only. |
| `effective_number_of_assets` | Inverse Herfindahl index of gross weights: 1 / sum(s_i^2), s_i = \|w_i\| / sum\|w\|. |
| `kelly_bet_fraction` | Kelly for a bet: f* = (b*p - q) / b with q = 1 - p, b = net odds. |
| `kelly_continuous` | Kelly leverage for a continuous asset: f* = (mu - rf) / sigma^2. |
| `ledoit_wolf_covariance` | Ledoit-Wolf shrunk covariance (toward scaled identity) and its delta. |
| `ledoit_wolf_intensity` | Ledoit-Wolf (2004) shrinkage intensity toward the scaled identity. |
| `mean_variance_weights` | Markowitz weights w* = (1/gamma) * inv(Sigma) @ mu (no budget constraint). |
| `mean_variance_weights_budget` | Mean-variance weights that sum to 1 (Lagrange on the budget). |
| `min_variance_weights` | Fully-invested minimum variance weights: Sigma^-1 1 / (1' Sigma^-1 1). |
| `portfolio_variance` | Portfolio variance w' Sigma w. |
| `portfolio_volatility` | Portfolio volatility sqrt(w' Sigma w). |
| `risk_contributions` | Each asset's share of portfolio variance, w_i (Cov w)_i / (w' Cov w). Shares sum to 1. |
| `risk_parity_weights` | Long-only, fully invested weights with equal risk contributions. |
| `round_trip_return` | Compound a sequence of simple returns and return the total return. |
| `scaled_identity_target` | Target F = mean variance * identity (the Ledoit-Wolf 2004 target). |
| `sharpe_ratio` | Sharpe ratio = mean(R - rf) / std(R) (sample std, per period). |
| `shrink_covariance` | Sigma_hat = delta F + (1 - delta) S. |
| `two_asset_volatility` | Volatility of a two-asset portfolio with weights w1 and 1 - w1. |
| `volatility_drag_growth` | Geometric growth ~ arithmetic mean - sigma^2/2. |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### VI.1 Portfolio variance

$$
\sigma_p^2 = w^\top \Sigma \  w
$$

**Meaning.** Total risk of a portfolio from its weights and Σ.

**Application.** 2 assets, 20% vol each, ρ = 0.5, 50/50: portfolio vol = 17.3%.

Step by step:

1. Covariance of the pair: 0.5 × 0.20 × 0.20 = 0.02.
2. Σ = [[0.04, 0.02], [0.02, 0.04]].
3. wᵀΣw = 0.5² × 0.04 + 0.5² × 0.04 + 2 × 0.5 × 0.5 × 0.02 = 0.01 + 0.01 + 0.01 = 0.03.
4. √0.03 = 0.1732, so 17.3%.

Each asset alone has 20% vol. Mixing them gives 17.3%. The risk went down with no change in the assets.

**Check your understanding.** When does adding an asset lower risk?

<details><summary>Show answer</summary>

When ρ < 1. Take two assets with equal vol σ and weights 50/50. Portfolio vol = σ × √((1 + ρ) / 2). At ρ = 1 this is σ, no gain. At ρ = 0.5 it is 0.866σ. At ρ = 0 it is 0.707σ. At ρ = -1 it is 0. The cross term 2 w₁ w₂ ρ σ₁ σ₂ is the only place correlation enters, so any ρ below 1 makes the sum smaller than the weighted average of the vols.

</details>

**Code**

```python
from rhystic_math import covariance_from_vols_corr, portfolio_volatility

sigma = covariance_from_vols_corr([0.2, 0.2], [[1, 0.5], [0.5, 1]])
vol = portfolio_volatility([0.5, 0.5], sigma)
print(round(vol, 3))   # 0.173
```

<sub>Adapted from upstream note 3.2.</sub>

### VI.2 Shrinkage

$$
\hat{\Sigma} = \delta F + (1 - \delta) S
$$

**Meaning.** Blend the noisy sample matrix S with a simple target F (Ledoit-Wolf). δ is how much you trust the simple target.

**Application.** More stable weights and risk estimates.

Step by step: S = [[1, 0.8], [0.8, 1]], F = identity, δ = 0.5.

1. 0.5 × F = [[0.5, 0], [0, 0.5]].
2. 0.5 × S = [[0.5, 0.4], [0.4, 0.5]].
3. Sum = [[1, 0.4], [0.4, 1]]. The correlation went from 0.8 to 0.4.

**Check your understanding.** Explain the bias-variance trade-off.

<details><summary>Show answer</summary>

The sample matrix S is unbiased: on average it equals the truth. But with limited data it has high variance: it changes a lot from sample to sample, and its extreme eigenvalues are too extreme. The target F is biased (it ignores real structure) but it has almost no variance. Blending them gives up a little bias to cut a lot of variance. The total error (bias squared plus variance) falls for a well chosen δ. Ledoit-Wolf picks δ from the data: more assets and less history gives a larger δ.

</details>

**Code**

```python
import numpy as np
from rhystic_math import shrink_covariance

S = np.array([[1.0, 0.8], [0.8, 1.0]])
F = np.eye(2)
print(shrink_covariance(S, F, 0.5))
# [[1.  0.4]
#  [0.4 1. ]]
```

<sub>Adapted from upstream note 3.5.</sub>

### VI.3 Mean-variance weights

$$w^* = \frac{1}{\gamma}\ \Sigma^{-1}\mu$$

**Meaning.** Weights grow with expected return and shrink with risk (Markowitz).

**Application.** It is the base of portfolio construction. One asset with μ = 10%, volatility 20% (variance 0.04) and risk aversion γ = 2:
1. w = (1/2) × (1/0.04) × 0.10
2. w = 0.5 × 25 × 0.10 = 1.25

Higher μ raises the weight, higher variance lowers it. `mean_variance_weights_budget` adds a "weights sum to 1" constraint with a Lagrange multiplier.

**Check your understanding.** Why does it pile into estimation errors?

<details><summary>Show answer</summary>

Because it multiplies the estimate μ by Σ⁻¹. When two assets are highly correlated, Σ⁻¹ has very large entries, so a tiny change in μ becomes a huge change in weights. Example: two assets with 20% vol, correlation 0.99 and μ = 10% each give weights of about 1.26 each. Change one μ to 10.1% and the weights become about 0.01 and 2.51. The optimizer treats noise in μ as real edge and bets on it. Fixes: shrinkage, constraints, priors.
</details>

**Code**
```python
import numpy as np
from rhystic_math import mean_variance_weights

print(mean_variance_weights([0.10], [[0.04]], gamma=2))   # [1.25]
cov = np.array([[0.04, 0.0396], [0.0396, 0.04]])
print(mean_variance_weights([0.10, 0.101], cov).round(2))  # [0.01 2.51]
```

<sub>Adapted from upstream note 4.4.</sub>

### VI.4 Sharpe ratio

$$SR = \frac{R - r_f}{\sigma}, \qquad SR_{year} = SR_{day} \times \sqrt{252}$$

**Meaning.** Return per unit of risk.

**Application.** Daily SR 0.1 is about 1.59 a year.
1. There are about 252 trading days in a year.
2. sqrt(252) is about 15.87.
3. 0.1 x 15.87 = 1.587, which rounds to 1.59.

**Check your understanding.** Why can a high Sharpe strategy still blow up?

<details><summary>Show answer</summary>

Sharpe uses only the average and the standard deviation. It ignores fat tails, skew and hidden risk. A strategy that sells insurance (for example short options) earns small steady gains with a smooth curve and a high Sharpe, then takes one huge loss. Leverage also hides the danger: a high Sharpe with too much size can still be wiped out by one bad move.

</details>

**Code**
```python
from rhystic_math import annualize_sharpe

print(round(annualize_sharpe(0.1), 2))  # 1.59
# From a return series: sharpe_ratio(daily_returns, rf=0.0)
```

<sub>Adapted from upstream note 8.3.</sub>

### VI.5 Kelly criterion

$$f^* = \frac{bp - q}{b}, \qquad f^* = \frac{\mu - r}{\sigma^2}$$

**Meaning.** The bet size that maximizes long-run growth.

**Application.** p = 0.55, even odds: bet 10%. Most pros bet half.
1. Win chance p = 0.55, so q = 1 - 0.55 = 0.45. Even odds means b = 1.
2. f* = (1 x 0.55 - 0.45) / 1 = 0.10, so 10% of capital.
3. Half Kelly is 5%. It gives up some growth for much smaller swings.

**Check your understanding.** Why is full Kelly dangerous in practice?

<details><summary>Show answer</summary>

Kelly assumes you know p and the odds exactly. In real trading the edge is estimated and noisy, and betting more than the true Kelly lowers growth and can cause very deep drawdowns. Full Kelly also has large swings even when the inputs are right. Betting half Kelly keeps about three quarters of the growth with much less risk.

</details>

**Code**
```python
from rhystic_math import kelly_bet_fraction

f = kelly_bet_fraction(0.55, 1.0)
print(round(f, 4), round(f / 2, 4))  # 0.1 0.05
# Continuous version: kelly_continuous(mu, rf, sigma)
```

<sub>Adapted from upstream note 8.4.</sub>
