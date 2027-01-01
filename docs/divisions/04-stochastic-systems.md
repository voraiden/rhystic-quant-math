![Division IV: Stochastic Systems](../../assets/brand/divisions/stochastic-systems.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Stochastic Systems

# IV. Stochastic Systems

Models of random paths. Their assumptions (independence, constant volatility) are strong and often violated.

Module: `rhystic_math.stochastic_systems`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `brownian_increments` | Independent Brownian increments dW ~ N(0, dt) with dt = t / n_steps. |
| `doubling_strategy_ruin_probability` | Probability that a double-after-loss strategy hits a bankroll it cannot cover: losing streaks of length k where first_bet * (2^k - 1) > bankroll. Each round ends with a win (+first_bet) or a wipe-out; in a fair game the expected profit stays 0 (martingale), the rare wipe-out cancels the small wins. |
| `gamblers_ruin_unfair` | P(reach target before 0) for +1/-1 bets with win probability p. Equals start/target when p = 0.5. |
| `gamblers_ruin_win_probability` | Fair game, stop at 0 or target: P(reach target) = start / target. |
| `gbm_expected_price` | E[S_t] = S0 * exp(mu t). |
| `gbm_log_drift` | Drift of ln S: mu - sigma^2 / 2 (the typical growth rate). |
| `gbm_terminal_price` | Exact GBM solution: S_t = S0 * exp((mu - sigma^2/2) t + sigma W_t). |
| `ito_diffusion` | Coefficient of dW in df: sigma * f_x. |
| `ito_drift` | Drift of df under dX = mu dt + sigma dW: f_t + mu f_x + 1/2 sigma^2 f_xx. |
| `ito_log_drift` | Ito applied to f = ln S for dS = mu S dt + sigma S dW. With f_x = 1/S, f_xx = -1/S^2 the drift of d(ln S) is mu - sigma^2/2. |
| `quadratic_variation` | Sum of squared increments of a path. For Brownian motion this tends to t, which is the meaning of (dW)^2 = dt. |
| `random_walk_typical_distance` | Typical distance from the start (one standard deviation): sigma * sqrt(t). |
| `random_walk_variance` | Variance of a random walk after t steps: Var = t * sigma^2. |
| `simulate_brownian_motion` | Simulate Brownian paths W with W_0 = 0, W_t ~ N(0, t). |
| `simulate_gamblers_ruin` | Monte Carlo estimate of P(reach target before 0) with +1/-1 bets. |
| `simulate_gbm` | Simulate GBM paths with the exact discretisation. Shape (n_paths, n_steps + 1). |
| `simulate_random_walk` | Simulate fair +1/-1 random walks. |
| `volatility_drag` | Volatility drag: sigma^2 / 2 per year, the gap between the average return mu and the compounded (log) growth. |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### IV.1 Random walk

$$S_t = S_0 + \sum_{i=1}^{t} X_i, \qquad \operatorname{Var}(S_t - S_0) = t\ \sigma^2$$

**Meaning.** Distance grows with the square root of time, not with time.

**Application.** It explains why risk scales with the square root of the horizon.
Step by step: each step has variance 1 (it is +1 or -1). After 100 steps the variance is 100. The typical distance is the square root: sqrt(100) = 10. To double the typical distance you need 4 times as many steps. The same rule scales a daily volatility to a yearly one: multiply by sqrt(252), not by 252.

**Check your understanding.** 100 fair ±1 steps: what is the typical distance from the start?

<details><summary>Show answer</summary>

Each step has mean 0 and variance 1. Steps are independent, so variances add: Var = 100 · 1 = 100. Standard deviation = sqrt(100) = **10**.

</details>

**Code**

```python
from rhystic_math import random_walk_typical_distance

print(random_walk_typical_distance(100))  # 10.0
```

<sub>Adapted from upstream note 6.1.</sub>

### IV.2 Brownian motion

$$W_t \sim \mathcal{N}(0,\ t), \qquad (dW)^2 = dt$$

**Meaning.** A continuous random walk with independent steps.

**Application.** It is the building block of every continuous-time price model.
Step by step: cut one year into 250 steps, so dt = 1/250. Each step dW is normal with variance dt. The sum of 250 steps has variance 250 · (1/250) = 1, so W_1 ~ N(0, 1). Every price path in a Monte Carlo pricer is built from these steps.

**Check your understanding.** Why is (dW)² = dt and not 0?

<details><summary>Show answer</summary>

dW has variance dt, so (dW)² has mean dt. Its variance is 2·dt², which is far smaller than dt. Add up n squared steps: the mean total is n · dt = t and the spread shrinks to 2t²/n. So the sum of squares converges to t. It is not 0 because the path is rough: the steps are of size sqrt(dt), not dt. A smooth path has steps of size dt, so its squares add up to 0. This is why Brownian paths need an extra term in calculus.

</details>

**Code**

```python
from rhystic_math import simulate_brownian_motion, quadratic_variation

w = simulate_brownian_motion(n_steps=100_000, t=1.0, seed=3)[0]
print(round(quadratic_variation(w), 1))  # 1.0  (sum of (dW)^2 is about t)
```

<sub>Adapted from upstream note 6.2.</sub>

### IV.3 Geometric Brownian motion

$$dS = \mu S\ dt + \sigma S\ dW \quad\Longrightarrow\quad S_t = S_0 \exp\!\Big(\big(\mu - \tfrac{\sigma^2}{2}\big)t + \sigma W_t\Big)$$

**Meaning.** The solution is S_t = S_0 · exp((μ - σ²/2)t + σW_t). Returns, not price changes, are the random part.

**Application.** It is the standard stock model and the engine of Monte Carlo pricing.
Step by step: S_0 = 100, μ = 10%, σ = 20%, t = 1 and a typical shock W = 0. The exponent is (0.10 - 0.02) · 1 = 0.08. So S_1 = 100 · e^0.08 = 108.33. The average price is 100 · e^0.10 = 110.52, higher than the typical one, because gains are bigger than losses of the same log size.

**Check your understanding.** Why can a GBM price never go negative?

<details><summary>Show answer</summary>

The price is S_0 times an exponential. An exponential of any real number is positive. So if S_0 > 0, S_t > 0 for every outcome of W_t. Another way: the shock is multiplicative (σS dW). When S is near 0, the moves get small too, so the path cannot cross zero.

</details>

**Code**

```python
from rhystic_math import gbm_terminal_price, gbm_expected_price

print(round(float(gbm_terminal_price(100, 0.10, 0.20, 1.0, 0.0)), 2))  # 108.33
print(round(gbm_expected_price(100, 0.10, 1.0), 2))                    # 110.52
```

<sub>Adapted from upstream note 6.3.</sub>

### IV.4 Itô's lemma

$$df = \Big(f_t + \mu f_x + \tfrac{1}{2}\sigma^2 f_{xx}\Big)\ dt + \sigma f_x\ dW$$

**Meaning.** The chain rule for random processes, with an extra ½σ² term.

**Application.** It is how Black-Scholes is derived, and where volatility drag comes from.
Step by step with μ = 10% and σ = 20%: the log price has a drift of μ - σ²/2 = 0.10 - 0.02 = 0.08. The 2% gap is the volatility drag. A stock that returns 10% on average grows at about 8% per year when compounded.

**Check your understanding.** Apply Itô to f = ln S.

<details><summary>Show answer</summary>

For dS = μS dt + σS dW: f_t = 0, f_x = 1/S, f_xx = -1/S².
Drift: 0 + μS · (1/S) + ½σ²S² · (-1/S²) = μ - σ²/2.
Diffusion: σS · (1/S) = σ.
So d(ln S) = (μ - σ²/2) dt + σ dW. Integrating gives the GBM solution from 6.3.

</details>

**Code**

```python
from rhystic_math import ito_log_drift, volatility_drag

print(round(ito_log_drift(0.10, 0.20), 4))  # 0.08
print(round(volatility_drag(0.20), 4))      # 0.02
```

<sub>Adapted from upstream note 6.4.</sub>

### IV.5 Martingales and gambler's ruin

$$E[X_{t+1} \mid \text{now}] = X_t, \qquad P(\text{win}) = \frac{i}{N}$$

**Meaning.** In a fair game no betting system has an edge.

**Application.** It tells you what luck alone can and cannot do.
Step by step: start with 30, stop at 100 or at 0, fair coin, bet 1 each time. Your expected wealth stays 30 at all times. At the end you hold 100 with probability p and 0 with probability 1 - p, so 100p = 30, p = 30/100 = 30%.

**Check your understanding.** Can doubling your bet after losses beat a fair game?

<details><summary>Show answer</summary>

No. Say the bankroll is 1023 and the first bet is 1. You can survive 10 losses in a row (1+2+...+512 = 1023). The chance of that is (1/2)^10 = 1/1024, and it costs 1023. Otherwise you win 1. Expected result: (1023/1024) · 1 - (1/1024) · 1023 = 0. The betting system only changes the shape of the outcome: many small wins and a rare huge loss. The expected value stays 0, because a sum of fair bets is still a martingale.

</details>

**Code**

```python
from rhystic_math import gamblers_ruin_win_probability, doubling_strategy_ruin_probability

print(gamblers_ruin_win_probability(30, 100))                  # 0.3
print(round(doubling_strategy_ruin_probability(1023), 6))      # 0.000977
```

<sub>Adapted from upstream note 6.5.</sub>
