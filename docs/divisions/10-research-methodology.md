![Division X: Research Methodology](../../assets/brand/divisions/research-methodology.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Research Methodology

# X. Research Methodology

Guarding against self-deception: multiple testing, leakage and selection bias.

Module: `rhystic_math.research_methodology`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `benjamini_hochberg` | Benjamini-Hochberg adjusted p-values: controls the false discovery rate. |
| `bonferroni_alpha` | Per-test threshold that keeps the family-wise error near alpha. |
| `check_strategy` | Check a strategy's returns: Sharpe significance, deflation, drawdown, risk, Kelly, verdict. |
| `deflated_sharpe_ratio` | PSR against the approximate expected maximum Sharpe of independent null trials. |
| `expected_false_wins` | Expected number of fake winners: N * alpha. |
| `expected_max_sharpe` | SR0: the Sharpe the luckiest of N worthless tries is expected to show. |
| `holm_adjust` | Holm step-down adjusted p-values: controls the family-wise error under any dependence. |
| `lag_signal` | Shift a signal forward in time so it is traded only after it is known. |
| `min_track_record_length` | Observations needed for the PSR to reach ``confidence`` (per-period SR). |
| `periods_for_t_stat` | Periods needed for a given Sharpe to reach t_target: T = (t / SR)^2. |
| `point_in_time_split` | Separate training and evaluation rows using information availability. |
| `prob_at_least_one_false_win` | P(at least one false win) = 1 - (1 - alpha)^N. |
| `probabilistic_sharpe_ratio` | Normal-approximation score for exceeding a per-period Sharpe benchmark. |
| `purged_kfold_splits` | K-fold splits of ordered data with contiguous test blocks, purging and an embargo. |
| `rank_ic` | Cross-sectional Spearman IC against subsequent holding-period returns. |
| `sharpe_p_value` | Normal-approximation p-value for a Sharpe t-stat. |
| `sharpe_t_stat` | t-stat of a Sharpe ratio: t ~ SR * sqrt(T). |
| `sharpe_t_stat_autocorr` | Sharpe t-stat adjusted for autocorrelation with a Newey-West (Bartlett) correction. |
| `stationary_bootstrap_indices` | Indices for one stationary-bootstrap resample (Politis-Romano 1994). |
| `strategy_returns` | Per-period strategy return: position * asset return - cost * \|trade\|. |
| `survivorship_bias` | Average return of survivors minus the average of everything that was ever listed. |
| `tests_for_false_win_prob` | Number of tests at which P(>=1 false win) reaches target_prob. |
| `walk_forward_splits` | Yield (train_idx, test_idx) pairs that roll forward through time. |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### X.1 t-stat of a Sharpe

$$
t \approx SR \times \sqrt{T}
$$

**Meaning.** Signal-to-noise of a return series. SR and T must be in the same period units.

**Application.** Monthly SR 0.2 over 36 months gives t = 1.2. Not significant.

Worked arithmetic:

1. $\sqrt{36} = 6$
2. $t = 0.2 \times 6 = 1.2$
3. A common bar is $|t| > 2$. So 1.2 is not enough.

**Check your understanding.** Annual Sharpe 1 over 4 years. What is the t-stat?

<details><summary>Show answer</summary>

$t = 1 \times \sqrt{4} = 2$. Borderline: it sits right at the usual bar, so it is not strong proof. To reach $t = 2$ with a Sharpe of 0.5 you would need $T = (2/0.5)^2 = 16$ years.

</details>

**Code**

```python
from rhystic_math import sharpe_t_stat

print(sharpe_t_stat(0.2, 36))  # 1.2
print(sharpe_t_stat(1.0, 4))   # 2.0
```

For autocorrelated returns use `sharpe_t_stat_autocorr(returns)` (Lo 2002): trending returns give a smaller t.

<sub>Adapted from upstream note 2.2.</sub>

### X.2 Multiple testing

$$
P(\geq 1 \text{ false win}) = 1 - (1 - \alpha)^{N}
$$

**Meaning.** Test enough ideas and some pass by luck.

**Application.** 20 tests at 5% gives a 64% chance of at least one fake winner. Knowing this stops you from trading a lucky backtest.

Worked arithmetic:

1. Chance that one test does not fake a win: $1 - 0.05 = 0.95$.
2. Chance that all 20 stay clean: $0.95^{20} \approx 0.358$.
3. Chance of at least one fake winner: $1 - 0.358 = 0.642$, about 64%.

**Check your understanding.** Why is your best backtest overstated?

<details><summary>Show answer</summary>

You picked it because it was the best of many. The best of N noisy results is biased upward, even if every idea is worthless. With 20 tests at 5% you expect $20 \times 0.05 = 1$ fake winner. Fixes: count every test you ran, use a stricter bar such as Bonferroni ($\alpha / N$, here 0.25%), and confirm on data the search never touched.

</details>

**Code**

```python
from rhystic_math import prob_at_least_one_false_win

print(round(prob_at_least_one_false_win(20, 0.05), 2))  # 0.64
```

<sub>Adapted from upstream note 2.5.</sub>

### X.3 Backtest biases

$$
\text{signal at } t \;\rightarrow\; \text{trade at } t+1
$$

**Meaning.** Look-ahead, survivorship, data snooping, missing costs.

**Application.** These are the four leaks behind most fake backtests. Fixing them does not add profit. It stops you from trading a strategy that never worked.

- Look-ahead: the signal uses data you would not have had yet. Trade it one bar later and the edge often vanishes.
- Survivorship: you test only the assets that still exist today. The dead ones were the losers.
- Data snooping: you try many ideas and keep the best one (see 10.3).
- Missing costs: every trade pays spread and fees. A strategy that flips often can lose all its edge there.

Worked example. A "signal" that is the sign of the same bar's return, on 5,000 bars of random noise with 1% volatility:

1. Traded on the same bar (look-ahead), the average return is +0.8% per bar.
2. Traded on the next bar (the honest way), it is -0.01% per bar.
3. The edge was never there. It was the look-ahead.

**Check your understanding.** Name three ways a backtest can lie.

<details><summary>Show answer</summary>

1. Look-ahead bias: using information that was not known at decision time (a close price used to trade at that close, restated data, a label built from future bars). Fix: signal at t, trade at t + 1.
2. Survivorship bias: the data contains only assets that survived. Delisted losers are missing, so average returns look better. Example: survivors return +10% and +6%, but with two dead assets at -50% and -30% the full universe averages -16%. The bias is 8% - (-16%) = 24 points.
3. Data snooping (many trials): test 100 ideas and the best one looks good by luck. Fix: deflated Sharpe (10.3).
4. Missing costs: spread, fees, slippage and market impact are ignored.

</details>

**Code.**

```python
import numpy as np
from rhystic_math import strategy_returns, survivorship_bias

r = np.random.default_rng(1).normal(0, 0.01, 5000)
sig = np.sign(r)                                    # peeks at the same bar
print(round(strategy_returns(sig, r, lag=0).mean(), 4))   # 0.008   (fake)
print(round(strategy_returns(sig, r, lag=1).mean(), 4))   # -0.0001 (honest)
print(survivorship_bias([0.10, 0.06, -0.50, -0.30], [True, True, False, False]))  # 0.24
```

<sub>Adapted from upstream note 10.1.</sub>

### X.4 Walk-forward validation

$$
\text{train [past]} \;\rightarrow\; \text{test [next block]} \;\rightarrow\; \text{roll}
$$

**Meaning.** Always test on data the model has never seen. Purge overlapping labels.

**Application.** It is the only honest estimate of out-of-sample performance. You fit on a block of the past, score on the block right after it, then slide forward and repeat. Every test block is used once and never leaks into an earlier training block.

Worked example with 10 samples, a train window of 5, a test window of 2 and a purge of 1:

1. Fold 1: train on samples 0 to 3 (sample 4 is purged), test on 5 and 6.
2. Roll forward by 2. Fold 2: train on 2 to 5 (sample 6 is purged), test on 7 and 8.
3. The purge removes the train samples whose labels look ahead into the test block.

**Check your understanding.** Why is shuffled k-fold wrong for time series?

<details><summary>Show answer</summary>

Shuffling mixes future rows into the training set. The model then learns from data that comes after the rows it is tested on, which is look-ahead. Returns and labels also overlap in time and are autocorrelated, so a test row has near-copies in the training set. The score looks great and the live result does not. Use walk-forward splits, purge training rows whose labels overlap the test block, and add an embargo (a small gap) after it if features are autocorrelated.

</details>

**Code.**

```python
from rhystic_math import walk_forward_splits

for train, test in walk_forward_splits(10, 5, 2, purge=1):
    print(train.tolist(), test.tolist())
# [0, 1, 2, 3] [5, 6]
# [2, 3, 4, 5] [7, 8]
```

<sub>Adapted from upstream note 10.2.</sub>

### X.5 Deflated Sharpe

$$
SR_0 = \sigma(SR)\left[(1-\gamma)\ \Phi^{-1}\!\left(1-\frac{1}{N}\right) + \gamma\ \Phi^{-1}\!\left(1-\frac{1}{Ne}\right)\right]
$$

Here $N$ is the number of strategies tried, $\gamma \approx 0.5772$ is the Euler-Mascheroni constant and $\Phi^{-1}$ is the inverse normal CDF.

**Meaning.** The Sharpe the luckiest of N worthless tries would show.

**Application.** With N = 50 and $\sigma(SR) = 0.5$, you must beat 1.14.

1. $\Phi^{-1}(1 - 1/50) = \Phi^{-1}(0.98) = 2.054$
2. $\Phi^{-1}(1 - 1/(50e)) = \Phi^{-1}(0.99264) = 2.439$
3. $SR_0 = 0.5 \times [(1 - 0.5772) \times 2.054 + 0.5772 \times 2.439] = 0.5 \times [0.868 + 1.408] = 1.14$

A best Sharpe of 1.0 out of 50 tries is below the luck line. It is not evidence of an edge.

**Check your understanding.** You tested 100 strategies. Is the best one real?

<details><summary>Show answer</summary>

Not on its raw Sharpe. With N = 100 and $\sigma(SR) = 0.5$, pure luck is expected to give a best Sharpe of about 1.27 (Φ⁻¹(0.99) = 2.326 and Φ⁻¹(1 - 1/(100e)) = 2.680, so SR0 = 0.5 × [0.4228 × 2.326 + 0.5772 × 2.680] = 1.27). Real only if the best Sharpe clearly beats that number. Then ask for the deflated Sharpe probability, a walk-forward test and a small, honest count of everything you tried (including the ideas you dropped).

</details>

**Code.**

```python
from rhystic_math import expected_max_sharpe, deflated_sharpe_ratio

print(round(expected_max_sharpe(50, 0.5), 2))    # 1.14
print(round(expected_max_sharpe(100, 0.5), 2))   # 1.27
# probability that a per-period Sharpe of 0.3 over 250 bars beats the expected best of 100 unskilled tries (significance after multiple testing, not proof it is real)
print(round(deflated_sharpe_ratio(0.3, 100, 0.1, 250), 3))  # 0.766
```

<sub>Adapted from upstream note 10.3.</sub>
