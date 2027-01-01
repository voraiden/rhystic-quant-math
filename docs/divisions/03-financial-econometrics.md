![Division III: Financial Econometrics](../../assets/brand/divisions/financial-econometrics.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Financial Econometrics

# III. Financial Econometrics

Estimating relationships in data that arrives in time order, and testing whether they persist.

Module: `rhystic_math.financial_econometrics`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `acf` | Autocorrelations for lags 0..nlags. |
| `adf_statistic` | ADF t-statistic of gamma in dy_t = a + gamma*y_{t-1} + sum phi_i dy_{t-i} + e_t. |
| `adf_test` | ADF test with constant. Reject unit root (series is stationary) when stat < critical value. |
| `annualize_vol` | Scale a per-period volatility to a year: sigma * sqrt(periods). |
| `autocorrelation` | Lag-k autocorrelation (standard ACF estimator, demeaned, divided by variance). |
| `coint_test` | Engle-Granger cointegration test: OLS ln A = c + beta ln B, then ADF on the residual judged against MacKinnon cointegration critical values (not ordinary ADF ones). |
| `correlation` | Pearson correlation rho = Cov(X, Y) / (sigma_x sigma_y). |
| `deannualize_vol` | Inverse of annualize_vol: sigma / sqrt(periods). |
| `garch_forecast` | Variance forecasts for steps 1..horizon given the one-step variance var_now. |
| `garch_long_run_variance` | omega / (1 - alpha - beta). Requires alpha + beta < 1. |
| `garch_neg_loglik` | Gaussian negative log-likelihood of GARCH(1,1). Pass to scipy.optimize.minimize to fit. |
| `garch_next_variance` | sigma_t^2 = omega + alpha eps_{t-1}^2 + beta sigma_{t-1}^2. |
| `garch_variance_path` | Conditional variances sigma_t^2 for each return (residual eps_t = r_t, zero mean). |
| `half_life` | Half-life in bars of a spread with ds_t = lambda * s_{t-1} + e_t. |
| `half_life_from_series` | Estimate lambda from the spread, then return its half-life (inf if not reverting). |
| `hedge_ratio` | OLS fit ln A = c + beta ln B. Returns (beta, intercept). |
| `ljung_box` | Ljung-Box Q = n(n+2) sum rho_k^2/(n-k), chi-squared with `lags` degrees of freedom. |
| `log_returns` | Log returns r_t = ln(P_t / P_{t-1}). They add up over time. |
| `mackinnon_coint_crit` | MacKinnon (2010) finite-sample critical values for Engle-Granger, 2 variables, constant. |
| `mean_reversion_speed` | lambda from ds_t = lambda * s_{t-1} + c + e_t (OLS). Negative means reverting. |
| `newey_west_se` | OLS with Newey-West (Bartlett kernel) heteroskedasticity and autocorrelation robust errors. |
| `ols_beta` | OLS weights beta = (X'X)^-1 X'y, solved with least squares. |
| `ols_beta_one_variable` | One-variable slope: beta = Cov(x, y) / Var(x). |
| `ols_fit` | Fit y = alpha + beta x. Returns (alpha, beta, r_squared). |
| `r_squared` | R^2 = 1 - SS_res / SS_tot. |
| `simple_returns` | Simple returns P_t / P_{t-1} - 1. |
| `spread` | Spread s = ln A - beta ln B. If beta is None it is estimated by OLS. |
| `variance_ratio` | Lo-MacKinlay variance ratio VR(q) = Var(q-period return) / (q Var(1-period return)). |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### III.1 OLS regression

$$
\beta = (X^{\top} X)^{-1} X^{\top} y
$$

With one variable this becomes $\beta = \dfrac{\mathrm{Cov}(x, y)}{\mathrm{Var}(x)}$.

**Meaning.** The best-fit linear weights.

**Application.** Hedge ratios, factor exposures, signal weights.

Worked example with $x = [1,2,3,4,5]$ and $y = [2,4,5,4,5]$:

1. Means: $\bar{x} = 3$, $\bar{y} = 4$.
2. $\sum (x - \bar{x})(y - \bar{y}) = 6$.
3. $\sum (x - \bar{x})^2 = 10$.
4. $\beta = 6 / 10 = 0.6$. To hedge one unit of $y$ you hold 0.6 units of $x$.

**Check your understanding.** Derive the one-variable $\beta$ from scratch.

<details><summary>Show answer</summary>

Minimise the squared error $S(a, b) = \sum (y_i - a - b x_i)^2$.

1. $\partial S / \partial a = 0$ gives $a = \bar{y} - b \bar{x}$.
2. $\partial S / \partial b = 0$ gives $\sum x_i (y_i - a - b x_i) = 0$.
3. Put $a$ in: $\sum (x_i - \bar{x})(y_i - \bar{y}) = b \sum (x_i - \bar{x})^2$.
4. So $b = \mathrm{Cov}(x, y) / \mathrm{Var}(x)$.

</details>

**Code**

```python
from rhystic_math import ols_beta_one_variable

x = [1, 2, 3, 4, 5]
y = [2, 4, 5, 4, 5]
print(round(ols_beta_one_variable(x, y), 2))  # 0.6
```

<sub>Adapted from upstream note 2.3.</sub>

### III.2 Correlation and R²

$$
\rho = \frac{\mathrm{Cov}(X, Y)}{\sigma_X \  \sigma_Y}
\qquad
R^2 = 1 - \frac{SS_{res}}{SS_{tot}}
$$

**Meaning.** How tightly two series move together, and how much variance a model explains.

**Application.** In markets a tiny R² can still be a real, tradable edge.

Worked example: a signal explains 1% of daily return variance, so $R^2 = 0.01$ and $\rho = 0.1$. That looks weak. But it can still be a small, steady edge if it is real and repeated over many trades. Check it with the standard error (2.1), not by eye.

**Check your understanding.** X is symmetric around 0. What is Corr(X, X²)? Are they independent?

<details><summary>Show answer</summary>

Corr(X, X²) = 0, yet they are not independent.

1. $\mathrm{Cov}(X, X^2) = E[X^3] - E[X]\ E[X^2]$.
2. X is symmetric around 0, so $E[X] = 0$ and $E[X^3] = 0$.
3. So the covariance is 0, and so is the correlation.
4. But if you know X, you know X² exactly. Correlation only sees straight-line links.

</details>

**Code**

```python
import numpy as np
from rhystic_math import correlation

x = np.array([-2, -1, 0, 1, 2.0])
print(correlation(x, x**2))  # 0.0
```

<sub>Adapted from upstream note 2.4.</sub>

### III.3 Log returns

$$
r_t = \ln\!\left(\frac{P_t}{P_{t-1}}\right), \qquad \sigma_{\text{yr}} = \sigma_{\text{day}}\sqrt{252}
$$

**Meaning.** Returns that add up over time.

**Application.** 1% daily vol is about 15.9% a year. This is how you put every strategy on the same yearly scale.

1. Daily vol: 0.01.
2. There are about 252 trading days in a year, so multiply by $\sqrt{252} \approx 15.8745$.
3. $0.01 \times 15.8745 = 0.1587$, about 15.9% a year.

**Check your understanding.** Why use log returns, not simple returns?

<details><summary>Show answer</summary>

Log returns add across time: the return over many days is the plain sum of the daily ones. Simple returns must be multiplied. Example: up 10%, then down to the start. Log returns: $+0.0953 - 0.0953 = 0$. Simple returns: $+10\%$ and $-9.09\%$ do not cancel by adding. Log returns are also closer to symmetric and easier to model as normal. For small moves, log and simple returns are almost equal.

</details>

**Code**

```python
from rhystic_math import log_returns, annualize_vol

print(log_returns([100, 101]))   # [0.00995033]
print(annualize_vol(0.01))       # 0.15874507866387544
```

<sub>Adapted from upstream note 5.1.</sub>

### III.4 Autocorrelation

$$
\rho_k = \operatorname{Corr}(r_t,\  r_{t-k})
$$

**Meaning.** Does today say anything about tomorrow?

**Application.** Positive: momentum. Negative: mean reversion. Pick the strategy type from the sign.

1. Compute the lag-1 autocorrelation of returns.
2. If $\rho_1 > 0$, a move tends to continue, so follow it.
3. If $\rho_1 < 0$, a move tends to reverse, so fade it.

**Check your understanding.** What does negative lag-1 autocorrelation imply?

<details><summary>Show answer</summary>

An up day tends to be followed by a down day, and the other way round. This is mean reversion at the one-day scale. A fade strategy fits this. It is also seen in bid-ask bounce on tiny time scales. Example: the series $+1, -1, +1, -1, +1, -1$ has $\rho_1 = -0.83$. Costs matter: a weak negative value can vanish after fees.

</details>

**Code**

```python
from rhystic_math import autocorrelation

x = [1, -1, 1, -1, 1, -1]
print(autocorrelation(x, 1))     # -0.8333333333333334
```

<sub>Adapted from upstream note 5.2.</sub>

### III.5 Stationarity (ADF)

$$
\Delta y_t = \alpha + \gamma\  y_{t-1} + \sum_{i=1}^{p} \phi_i\  \Delta y_{t-i} + \varepsilon_t
$$

**Meaning.** Reject $\gamma = 0$ and the series keeps returning to its mean.

**Application.** Only stationary spreads can be traded for reversion. Test first, trade second.

1. Regress the change $\Delta y_t$ on the lagged level $y_{t-1}$.
2. Take the t-statistic of $\gamma$.
3. With a constant, the 5% critical value is about $-2.86$.
4. If the statistic is below $-2.86$, reject the unit root. The series is stationary.

**Check your understanding.** Are prices stationary? No. Returns roughly are.

<details><summary>Show answer</summary>

No. Prices wander like a random walk: their mean and variance change over time, and the ADF test does not reject the unit root. Returns (the differences of log prices) have a stable mean and variance, so the test rejects the unit root. That is why models are built on returns, and why a trade on "price returns to its mean" needs a spread that passes the test.

</details>

**Code**

```python
import numpy as np
from rhystic_math import adf_test

rng = np.random.default_rng(42)
returns = rng.normal(0, 0.01, 1000)
prices = 100 * np.exp(np.cumsum(returns))
print(adf_test(prices)["stationary_5pct"])    # False
print(adf_test(returns)["stationary_5pct"])   # True
```

<sub>Adapted from upstream note 5.3.</sub>

### III.6 Cointegration and half-life

$$
s_t = \ln A_t - \beta \ln B_t, \qquad t_{1/2} = -\frac{\ln 2}{\ln(1+\lambda)}
$$

**Meaning.** Two prices tied together, and how fast their gap closes.

**Application.** Pairs trading. $\lambda = -0.05$ gives a 13.5-day half-life.

1. The spread follows $\Delta s_t = \lambda\  s_{t-1} + c + \varepsilon_t$.
2. $\lambda = -0.05$ means 5% of the gap closes each day.
3. The gap shrinks by a factor $(1+\lambda) = 0.95$ per day, so half-life $= -\ln 2 / \ln(1+\lambda) = 0.6931 / 0.0513 = 13.51$, about 13.5 days. (The shortcut $-\ln 2/\lambda = 13.9$ is the continuous-time approximation and overstates it; a gap that halves every day, $\lambda=-0.5$, has half-life exactly 1.) For $-2<\lambda\le-1$ the spread flips sign each day while shrinking; the half-life is that of its amplitude. $\lambda\ge0$ or $\lambda\le-2$ is not mean-reverting.
   Cointegration is decided with Engle-Granger: OLS spread, then ADF on it against MacKinnon (2010) critical values (about -3.34 at 5%, not -2.86), because OLS fits the spread to look stationary. Code: `coint_test`, `mackinnon_coint_crit`.
4. Use it to choose the holding period: a 14-day half-life is not a one-day trade.

**Check your understanding.** Correlation vs cointegration: explain the difference.

<details><summary>Show answer</summary>

Correlation says two returns move together day by day. Cointegration says two price levels are tied: a mix of them, the spread, is stationary and keeps coming back. Two stocks can be highly correlated and still drift apart forever. Two others can have low daily correlation and be cointegrated. Pairs trading needs cointegration, because only then the gap has a reason to close.

</details>

**Code**

```python
from rhystic_math import half_life

print(half_life(-0.05))          # 13.51...
```

<sub>Adapted from upstream note 5.4.</sub>

### III.7 GARCH(1,1)

$$
\sigma_t^2 = \omega + \alpha\  \varepsilon_{t-1}^2 + \beta\  \sigma_{t-1}^2, \qquad \bar\sigma^2 = \frac{\omega}{1 - \alpha - \beta}
$$

**Meaning.** Volatility clusters: calm follows calm, storms follow storms.

**Application.** Forecast vol for sizing. Long-run variance $= \omega / (1 - \alpha - \beta)$.

1. Take $\omega = 0.00001$, $\alpha = 0.08$, $\beta = 0.9$.
2. $\alpha + \beta = 0.98 < 1$, so the process is stable.
3. Long-run variance $= 0.00001 / 0.02 = 0.0005$.
4. Long-run daily vol $= \sqrt{0.0005} \approx 2.24\%$.
5. Size positions smaller when today's forecast is above this level.

**Check your understanding.** Why does volatility cluster?

<details><summary>Show answer</summary>

News and fear arrive in bunches, and people react to each other: a big move triggers stops, margin calls and hedging, which cause more big moves. Information is absorbed over days, not at once. So a large shock today raises the expected size of tomorrow's moves. GARCH captures this: the $\alpha \varepsilon^2$ term lifts variance after a shock, and $\beta$ makes it fade slowly. The sign of returns stays hard to predict, but their size does not.

</details>

**Code**

```python
from rhystic_math import garch_long_run_variance, garch_next_variance

print(garch_long_run_variance(0.00001, 0.08, 0.9))        # 0.0005 (0.00049999...)
print(garch_next_variance(0.00001, 0.08, 0.9, 0.03, 0.0005))  # 0.000532
```

<sub>Adapted from upstream note 5.5.</sub>
