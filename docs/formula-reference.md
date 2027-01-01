# Formula reference

Generated from `data/formulas.json` by `scripts/generate_docs.py`. Formulas and descriptions are inherited from the upstream project and reorganised by division; see [ATTRIBUTION.md](../ATTRIBUTION.md).

## I. Foundations

| # | Formula | Expression | Meaning |
|---|---|---|---|
| I.1 | Bayes' rule | P(A \| B) = P(B \| A) P(A) / P(B) | Update a belief when new evidence arrives. |
| I.2 | Linearity of expectation | E[X + Y] = E[X] + E[Y] | The average of a sum is the sum of averages, even if they depend on each other. |
| I.3 | Variance | Var(X) = E[X²] - (E[X])² | How widely outcomes spread around the average. |
| I.4 | Total expectation | E[X] = E[ E[X \| Y] ] | Average over scenarios, weighted by how likely each one is. |
| I.5 | Key distributions | Geometric E = 1/p · Poisson P(k) = λᵏ e^(-λ) / k! · Normal 68/95/99.7 | The shapes randomness usually takes. |
| I.6 | Standard error | SE = σ / √n | How uncertain an average is. |

## II. Mathematical Methods

| # | Formula | Expression | Meaning |
|---|---|---|---|
| II.1 | Covariance matrix | Σᵢⱼ = Cov(rᵢ, rⱼ) | A table of how every pair of assets moves together. |
| II.2 | Eigenvalues and PCA | Σ = Q Λ Qᵀ · share = λₖ / Σλ | Find the few hidden drivers behind many series. |
| II.3 | Inverse and conditioning | κ = λₘₐₓ / λₘᵢₙ | A large κ means Σ⁻¹ blows up small errors. |
| II.4 | Taylor expansion | f(x + h) ≈ f(x) + f′(x)h + ½ f″(x)h² | Approximate any smooth function near a point. |
| II.5 | Gradient descent | θ ← θ - η ∇L(θ) | Step downhill on the error, again and again. |
| II.6 | Lagrange multipliers | ∇f = λ ∇g | Optimize something under a constraint. |
| II.7 | Convexity and Jensen | E[f(X)] ≥ f(E[X]) for convex f | Averages of curved functions are not the function of the average. |

## III. Financial Econometrics

| # | Formula | Expression | Meaning |
|---|---|---|---|
| III.1 | OLS regression | β = (XᵀX)⁻¹ Xᵀ y | The best-fit linear weights. One variable: β = Cov(x, y) / Var(x). |
| III.2 | Correlation and R² | ρ = Cov(X, Y) / (σₓ σy) · R² = 1 - SSᵣₑₛ / SSₜₒₜ | How tightly two series move together, and how much variance a model explains. |
| III.3 | Log returns | r = ln(Pₜ / Pₜ₋₁) · σyr = σday √252 | Returns that add up over time. |
| III.4 | Autocorrelation | ρₖ = Corr(rₜ, rₜ₋ₖ) | Does today say anything about tomorrow? |
| III.5 | Stationarity (ADF) | Δyₜ = α + γ yₜ₋₁ + … + εₜ | Reject γ = 0 and the series keeps returning to its mean. |
| III.6 | Cointegration and half-life | s = ln A - β ln B · half-life = -ln 2 / ln(1 + λ) | Two prices tied together, and how fast their gap closes. |
| III.7 | GARCH(1,1) | σₜ² = ω + α εₜ₋₁² + β σₜ₋₁² | Volatility clusters: calm follows calm, storms follow storms. |

## IV. Stochastic Systems

| # | Formula | Expression | Meaning |
|---|---|---|---|
| IV.1 | Random walk | Sₜ = S₀ + Σ Xᵢ · Var = t σ² | Distance grows with √time, not time. |
| IV.2 | Brownian motion | Wₜ ~ N(0, t) · (dW)² = dt | A continuous random walk with independent steps. |
| IV.3 | Geometric Brownian motion | dS = μS dt + σS dW | Solution: Sₜ = S₀ exp((μ - σ²/2)t + σWₜ). |
| IV.4 | Itô's lemma | df = (fₜ + μ fₓ + ½σ² fₓₓ) dt + σ fₓ dW | The chain rule for random processes, with an extra ½σ² term. |
| IV.5 | Martingales and gambler's ruin | E[Xₜ₊₁ \| now] = Xₜ · P(win) = i / N | In a fair game no betting system has an edge. |

## V. Asset Pricing

| # | Formula | Expression | Meaning |
|---|---|---|---|
| V.1 | Black-Scholes | C = S N(d₁) - K e⁻ʳᵀ N(d₂) | d₁ = [ln(S/K) + (r + σ²/2)T] / (σ√T), d₂ = d₁ - σ√T. |
| V.2 | Put-call parity | C - P = S - K e⁻ʳᵀ | Calls and puts are locked together. |
| V.3 | The Greeks | Δ = ∂V/∂S · Γ = ∂²V/∂S² · Θ = ∂V/∂t · ν = ∂V/∂σ | How the price reacts to each risk. |
| V.4 | Implied volatility | σ such that BS(σ) = market price | The volatility the market is pricing in. |
| V.5 | Gamma P&L | P&L ≈ ½ Γ S² (σ²realized - σ²implied) dt | A delta-hedged option wins when realized vol beats implied. |
| V.6 | CAPM | E[Rᵢ] = r(f) + βᵢ (E[Rₘ] - r(f)) · β = Cov(Rᵢ, Rₘ)/Var(Rₘ) | Return you should expect just for taking market risk. |
| V.7 | Fama-French 3-factor | Rᵢ - r(f) = α + b MKT + s SMB + h HML + ε | Market, size and value explain much of stock returns. |

## VI. Portfolio Science

| # | Formula | Expression | Meaning |
|---|---|---|---|
| VI.1 | Portfolio variance | σₚ² = wᵀ Σ w | Total risk of a portfolio from its weights and Σ. |
| VI.2 | Shrinkage | Σ̂ = δ F + (1 - δ) S | Blend the noisy sample matrix S with a simple target F (Ledoit-Wolf). |
| VI.3 | Mean-variance weights | w* = (1/γ) Σ⁻¹ μ | Weights grow with expected return and shrink with risk (Markowitz). |
| VI.4 | Sharpe ratio | SR = (R - r(f)) / σ · SRyr = SRday × √252 | Return per unit of risk. |
| VI.5 | Kelly criterion | f* = (bp - q) / b · f* = (μ - r) / σ² | The bet size that maximizes long-run growth. |

## VII. Risk Analytics

| # | Formula | Expression | Meaning |
|---|---|---|---|
| VII.1 | VaR, ES and drawdown | VaR₉₅ = 1.645 σ V · ES₉₅ = σ φ(1.645)/0.05 V | Loss on a bad day, and the average loss beyond it. |

## VIII. Market Dynamics

| # | Formula | Expression | Meaning |
|---|---|---|---|
| VIII.1 | Spread and mid | mid = (bid + ask)/2 · spread = (ask - bid)/mid × 10⁴ bps | The fair price, and the cost to cross. |
| VIII.2 | Order-book imbalance | I = Q(bid) / (Q(bid) + Q(ask)) | Which side of the book is heavier. |
| VIII.3 | Square-root impact | ΔP/P ≈ Y σ √(Q / V) | Big orders move price, but less than in proportion. |
| VIII.4 | VWAP, TWAP, shortfall | VWAP = Σ pq / Σ q | TWAP = equal slices over time. Shortfall = paper P&L - real P&L. |
| VIII.5 | Avellaneda-Stoikov | r = s - q γ σ² (T - t) | Spread = γσ²(T - t) + (2/γ) ln(1 + γ/k). |

## IX. Computational Intelligence

| # | Formula | Expression | Meaning |
|---|---|---|---|
| IX.1 | Precision, recall, F1 | P = TP/(TP+FP) · R = TP/(TP+FN) · F1 = 2PR/(P+R) | How often your 'yes' is right, and how many real winners you catch. |
| IX.2 | Regime models (HMM) | P(sₜ \| sₜ₋₁) = transition matrix | Hidden market states, inferred from returns. |

## X. Research Methodology

| # | Formula | Expression | Meaning |
|---|---|---|---|
| X.1 | t-stat of a Sharpe | t ≈ SR × √T | Signal-to-noise of a return series (SR and T in the same period units). |
| X.2 | Multiple testing | P(≥1 false win) = 1 - (1 - α)ᴺ | Test enough ideas and some pass by luck. |
| X.3 | Backtest biases | signal at t → trade at t + 1 | Look-ahead, survivorship, data snooping, missing costs. |
| X.4 | Walk-forward validation | train [past] → test [next block] → roll | Always test on data the model has never seen. Purge overlapping labels. |
| X.5 | Deflated Sharpe | SR₀ = σ(SR) [(1-γ)Φ⁻¹(1 - 1/N) + γΦ⁻¹(1 - 1/(Ne))] | The Sharpe the luckiest of N worthless tries would show. |
