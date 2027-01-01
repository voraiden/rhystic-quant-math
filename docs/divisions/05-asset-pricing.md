![Division V: Asset Pricing](../../assets/brand/divisions/asset-pricing.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Asset Pricing

# V. Asset Pricing

What a payoff is worth under a model. A price is only as good as the model's assumptions.

Module: `rhystic_math.asset_pricing`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `alpha` | Alpha = realized return minus the CAPM expected return. |
| `beta` | Beta = Cov(R_i, R_m) / Var(R_m). |
| `binomial_option_price` | Cox-Ross-Rubinstein binomial tree price, European or American. |
| `black_scholes_call` | European call price, C = S e^(-qT) N(d1) - K e^(-rT) N(d2). q is a continuous dividend yield (Merton), default 0. |
| `black_scholes_put` | European put price, P = K exp(-rT) N(-d2) - S e^(-qT) N(-d1) (q = dividend yield, default 0). |
| `breakeven_move` | One-day (dt) break-even move for a delta-hedged long gamma position. |
| `call_from_put` | Call price from put-call parity, C = P + S - K exp(-rT). |
| `capm_expected_return` | CAPM: E[R_i] = rf + beta * (E[R_m] - rf). |
| `d1_d2` | Black-Scholes d1 and d2. |
| `delta` | Delta, dV/dS. Call: e^(-qT) N(d1). Put: e^(-qT) (N(d1) - 1). |
| `digital_option_price` | Cash-or-nothing European option: payout * exp(-rT) N(±d2). |
| `fama_french_expected_excess` | Model excess return: alpha + b*MKT + s*SMB + h*HML (error term has mean 0). |
| `gamma` | Gamma, d2V/dS2 = pdf(d1) / (S sigma sqrt(T)). Same for call and put. |
| `gamma_pnl` | Gamma P&L of a delta-hedged option over dt years. |
| `implied_vol` | Implied volatility: the sigma with BS(sigma) = market price (Brent root find). |
| `monte_carlo_option_price` | European price by exact simulation of the terminal price, with its standard error. |
| `ols_factor_loadings` | OLS fit of R_i - rf = alpha + b*MKT + s*SMB + h*HML + eps. |
| `option_pnl_taylor` | Option P&L ~ delta*dS + 0.5*gamma*dS^2 + theta*dt. |
| `parity_gap` | Arbitrage gap (C - P) - (S - K exp(-rT)). Zero means no arbitrage. |
| `put_from_call` | Put price from put-call parity, P = C - S + K exp(-rT). |
| `rho` | Rho, dV/dr per 1.00 of rate. |
| `theta` | Theta, dV/dt per year (negative for long options; divide by 365 for per day). |
| `vega` | Vega, dV/dsigma = S pdf(d1) sqrt(T), per 1.00 of vol (divide by 100 for 1 vol point). |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### V.1 Black-Scholes

$$C = S\ N(d_1) - K e^{-rT} N(d_2)$$

$$d_1 = \frac{\ln(S/K) + (r + \sigma^2/2)\ T}{\sigma\sqrt{T}}, \qquad d_2 = d_1 - \sigma\sqrt{T}$$

**Meaning.** the fair price of a European call if the stock moves like a smooth random walk with constant volatility. $N$ is the normal CDF.

**Application.** S = K = 100, r = 5%, σ = 20%, T = 1: call = 10.45. Compare this price with the market quote.
1. $d_1 = (\ln 1 + (0.05 + 0.02) \cdot 1) / 0.2 = 0.35$
2. $d_2 = 0.35 - 0.2 = 0.15$
3. $N(0.35) = 0.6368$, $N(0.15) = 0.5596$
4. $C = 100 \cdot 0.6368 - 100 \cdot e^{-0.05} \cdot 0.5596 = 63.68 - 53.23 = 10.45$

**Check your understanding.** What are the model's assumptions, and which fail first?

<details><summary>Show answer</summary>

Assumptions: constant volatility, constant rate, log-normal returns (no jumps), continuous trading with no costs, no dividends by default (pass `q=` for a continuous dividend yield, Merton), no arbitrage, European exercise.
The first to fail are constant volatility (the smile, see 7.4) and no jumps (gaps on news and crashes). Costs and discrete hedging also bite in practice. Short-dated out-of-the-money options show the failure most.

</details>

**Code:**
```python
from rhystic_math import black_scholes_call

call = black_scholes_call(S=100, K=100, r=0.05, sigma=0.2, T=1)
print(round(call, 2))   # 10.45
```

<sub>Adapted from upstream note 7.1.</sub>

### V.2 Put-call parity

$$C - P = S - K e^{-rT}$$

**Meaning.** a call and a put with the same strike and expiry are locked together. Know one, you know the other.

**Application.** same example: put = 10.45 - 100 + 95.12 = 5.57.
1. $K e^{-rT} = 100 \cdot e^{-0.05} = 95.12$
2. $P = C - S + K e^{-rT} = 10.45 - 100 + 95.12 = 5.57$

If the market breaks the link, the gap is a risk-free profit before costs.

**Check your understanding.** Given a call price, find the put. Spot the arbitrage.

<details><summary>Show answer</summary>

Given C = 10.45, S = K = 100, r = 5%, T = 1: P = 10.45 - 100 + 95.12 = 5.57.
Arbitrage: if the market put trades at 4.57 (cheaper than 5.57), then $C - P - S + Ke^{-rT} = 10.45 - 4.57 - 100 + 95.12 = 1.00 > 0$. Calls are rich versus puts. Sell the call, buy the put, buy the stock, borrow $95.12$ to fund it. At expiry the package pays exactly zero, and you keep the 1.00 today. If the gap is negative, do the opposite trades.

</details>

**Code:**
```python
from rhystic_math import put_from_call, parity_gap

print(round(put_from_call(10.45, S=100, K=100, r=0.05, T=1), 2))        # 5.57
print(round(parity_gap(10.45, 4.57, S=100, K=100, r=0.05, T=1), 2))     # 1.0
```

<sub>Adapted from upstream note 7.2.</sub>

### V.3 The Greeks

$$\Delta = \frac{\partial V}{\partial S}, \quad \Gamma = \frac{\partial^2 V}{\partial S^2}, \quad \Theta = \frac{\partial V}{\partial t}, \quad \nu = \frac{\partial V}{\partial \sigma}$$

**Meaning.** how the option price reacts to each risk: price of the stock, curvature, time passing, and volatility.

**Application.** hedge with them. In the example above, Δ = N(d₁) = 0.64.
1. $N(d_1) = N(0.35) = 0.6368$
2. One call moves about 0.64 per 1.00 move in the stock.
3. To hedge 1,000 long calls, short $0.6368 \times 1000 = 637$ shares.

**Check your understanding.** Why is gamma highest at the money near expiry?

<details><summary>Show answer</summary>

Gamma is the speed at which delta changes: $\Gamma = \phi(d_1) / (S\sigma\sqrt{T})$.
At the money, $d_1 \approx 0$, so the normal density $\phi$ is at its peak. As T shrinks, $\sqrt{T}$ in the denominator shrinks, so gamma grows. Near expiry an ATM option flips from delta about 0 to delta about 1 over a tiny price range, so delta changes extremely fast there. Far in or out of the money, delta is stuck near 0 or 1 and gamma is near zero.

</details>

**Code:**
```python
from rhystic_math import delta, gamma, vega, theta

print(round(delta(100, 100, 0.05, 0.2, 1), 2))   # 0.64
print(round(gamma(100, 100, 0.05, 0.2, 1), 4))   # 0.0188
print(round(vega(100, 100, 0.05, 0.2, 1), 2))    # 37.52 (per 1.00 of vol)
print(round(theta(100, 100, 0.05, 0.2, 1), 2))   # -6.41 (per year)
```

<sub>Adapted from upstream note 7.3.</sub>

### V.4 Implied volatility

$$\sigma_{\text{imp}} \text{ such that } \mathrm{BS}(\sigma_{\text{imp}}) = \text{market price}$$

**Meaning.** the volatility the market is pricing in. You cannot solve for it in closed form, so you search numerically.

**Application.** compare implied vs realized vol to find rich or cheap options.
1. Market call price: 10.45, so implied vol is 20%.
2. Measure the stock's realized vol, for example 15% over the last month.
3. Implied 20% is above realized 15%: options look rich. Implied below realized: options look cheap.

**Check your understanding.** What is the volatility smile and why does it exist?

<details><summary>Show answer</summary>

If Black-Scholes were right, implied vol would be the same for every strike. In real markets it is not: it forms a smile or a skew (in equities, usually higher for low strikes).
Why: real returns have fat tails and jumps, and volatility moves with price. Investors also pay up for downside protection, and dealers charge more for options that are costly to hedge. Higher implied vol on far strikes is the market's way of pricing the tails that Black-Scholes ignores.

</details>

**Code:**
```python
from rhystic_math import implied_vol

iv = implied_vol(10.45, S=100, K=100, r=0.05, T=1)
print(round(iv, 3))   # 0.2
```

<sub>Adapted from upstream note 7.4.</sub>

### V.5 Gamma P&L

$$\text{P\&L} \approx \tfrac{1}{2}\ \Gamma\  S^2 \left(\sigma_{\text{realized}}^2 - \sigma_{\text{implied}}^2\right) dt$$

**Meaning.** a delta-hedged option wins when realized vol beats implied vol, and loses when it does not.

**Application.** this is the core of volatility trading. Example for one day, Γ = 0.0188, S = 100, implied 20%, realized 30%, dt = 1/252:
1. $\tfrac{1}{2} \cdot 0.0188 \cdot 100^2 = 94.0$
2. $\sigma^2_{\text{realized}} - \sigma^2_{\text{implied}} = 0.09 - 0.04 = 0.05$
3. $94.0 \cdot 0.05 / 252 = 0.0186$ per option for the day (small per day; it adds up over many days and contracts).

**Check your understanding.** You are long gamma and the market goes flat. What happens?

<details><summary>Show answer</summary>

You lose money. Realized vol is near 0, so the formula gives $-\tfrac{1}{2}\Gamma S^2 \sigma_{\text{implied}}^2\  dt$. That is exactly the theta (time decay) you pay each day, and there are no moves to rebalance into. Long gamma pays off only when the stock moves more than the daily break-even move $S \sigma_{\text{imp}} \sqrt{dt}$ (about 1.26 here).

</details>

**Code:**
```python
from rhystic_math import gamma, gamma_pnl, breakeven_move

g = gamma(100, 100, 0.05, 0.2, 1)
print(round(gamma_pnl(g, 100, 0.30, 0.20, 1 / 252), 4))   # 0.0186
print(round(breakeven_move(0.20, 100, 1 / 252), 2))       # 1.26
```

<sub>Adapted from upstream note 7.5.</sub>

### V.6 CAPM

$$E[R_i] = r_f + \beta_i \left(E[R_m] - r_f\right), \qquad \beta_i = \frac{\mathrm{Cov}(R_i, R_m)}{\mathrm{Var}(R_m)}$$

**Meaning.** Return you should expect just for taking market risk.

**Application.** Separate real alpha from plain market exposure.
Example: risk-free 3%, market 8%, beta 1.5.
1. Market premium = 8% - 3% = 5%.
2. Expected return = 3% + 1.5 x 5% = 10.5%.
3. If you earned 12%, alpha = 12% - 10.5% = 1.5%. The rest was just market exposure.

**Check your understanding.** What is beta, and what is alpha?

<details><summary>Show answer</summary>

Beta is how much an asset moves when the market moves: covariance with the market divided by market variance. Beta 1.5 means a 1% market move tends to be a 1.5% move in the asset. Alpha is the return left over after you subtract what beta explains: realized return minus CAPM expected return. Working: 12% - (3% + 1.5 x 5%) = 1.5%.

</details>

**Code**
```python
from rhystic_math import capm_expected_return, alpha

exp = capm_expected_return(1.5, 0.03, 0.08)
print(round(exp, 4))                         # 0.105
print(round(alpha(0.12, 1.5, 0.03, 0.08), 4))  # 0.015
```

<sub>Adapted from upstream note 8.1.</sub>

### V.7 Fama-French 3-factor

$$R_i - r_f = \alpha + b\ \mathrm{MKT} + s\ \mathrm{SMB} + h\ \mathrm{HML} + \varepsilon$$

**Meaning.** Market, size and value explain much of stock returns.

**Application.** Check if your "alpha" is just a size or value tilt.
Example: a fund has b = 1, s = 0.5, h = 0.3. Factors this month: MKT 6%, SMB 2%, HML 3%.
1. Market part: 1 x 6% = 6%.
2. Size part: 0.5 x 2% = 1%.
3. Value part: 0.3 x 3% = 0.9%.
4. Total explained = 7.9%. Only what is left above 7.9% can be called alpha.

**Check your understanding.** Name the factors and what each one captures.

<details><summary>Show answer</summary>

MKT is the market return minus the risk-free rate: general market risk. SMB (small minus big) is the return of small stocks minus big stocks: the size premium. HML (high minus low) is the return of high book-to-market (value) stocks minus low (growth) stocks: the value premium. Regress your returns on the three to get loadings b, s, h and the intercept alpha.

</details>

**Code**
```python
from rhystic_math import fama_french_expected_excess

x = fama_french_expected_excess(0.0, 1.0, 0.5, 0.3, 0.06, 0.02, 0.03)
print(round(x, 4))  # 0.079
# With real data: ols_factor_loadings(excess_returns, factors) -> [alpha, b, s, h]
```

<sub>Adapted from upstream note 8.2.</sub>
