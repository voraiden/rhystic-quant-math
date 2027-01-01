![Division I: Foundations](../../assets/brand/divisions/foundations.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Foundations

# I. Foundations

Probability and sampling error: the language the other divisions are written in.

Module: `rhystic_math.foundations`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `bayes_posterior` | Posterior P(A \| positive) with the evidence expanded by total probability. |
| `bayes_rule` | P(A \| B) = P(B \| A) P(A) / P(B). |
| `beta_binomial_posterior` | Posterior of a success probability: Beta(a + successes, b + failures). |
| `conditional_entropy` | H(Y \| X) for a joint table with X along rows and Y along columns. |
| `coupon_collector_expectation` | Expected rolls to see all n faces (coupon collector): n * (1 + 1/2 + ... + 1/n). |
| `expected_fixed_points` | Expected number of cards in their own spot after a random shuffle of n cards. |
| `expected_portfolio_pnl` | Expected P&L of a book = sum of weight * expected P&L per position. |
| `expected_sum` | E[X1 + ... + Xn] = sum of E[Xi], dependence does not matter. |
| `expected_trials_until_success` | Expected number of independent trials until the first success: 1 / p. |
| `geometric_pmf` | P(first success on trial k) = (1 - p)^(k-1) p, k = 1, 2, ... |
| `js_divergence` | Jensen-Shannon divergence: mean KL divergence of p and q from their midpoint. |
| `kl_divergence` | Relative entropy D(p \|\| q) = sum p log(p / q). Infinite if q is 0 where p is not. |
| `mutual_information` | I(X; Y) = sum p(x,y) log[p(x,y) / (p(x) p(y))] for a joint probability table. |
| `normal_coverage` | Probability a normal variable lands within k standard deviations of its mean. |
| `poisson_cdf` | P(K <= k) for a Poisson(lam), e.g. chance of at most k orders in an interval. |
| `poisson_pmf` | Poisson P(K = k) = lam^k e^(-lam) / k! (k scalar or array of ints >= 0). |
| `required_sample_size` | Observations needed so that sigma / sqrt(n) equals target_se. |
| `sample_standard_error` | Standard error of the mean of a sample (uses ddof=1). |
| `shannon_entropy` | Shannon entropy H = -sum p log p, in bits for base 2. |
| `standard_error` | Standard error of a mean: SE = sigma / sqrt(n). |
| `total_expectation` | E[X] = sum over scenarios of P(Y = y) * E[X \| Y = y]. |
| `variance` | Var(X) = E[X^2] - (E[X])^2 for a discrete distribution. |
| `variance_of_sum` | Var(X + Y) = Var X + Var Y + 2 Cov(X, Y). |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### I.1 Bayes' rule

$$P(A \mid B) = \frac{P(B \mid A)\ P(A)}{P(B)}$$

**Meaning.** Update a belief when new evidence arrives.

**Application.** Update the odds that the regime changed after a news print.

Worked example. Say a regime change has a 10% prior. A bad news print shows up 80% of the time when the regime really changed, and 20% of the time when it did not.
1. Chance of a print AND a change: 0.8 x 0.10 = 0.08.
2. Chance of a print AND no change: 0.2 x 0.90 = 0.18.
3. Chance of a print at all: 0.08 + 0.18 = 0.26.
4. New belief: 0.08 / 0.26 = 0.31. The odds of a change went from 10% to 31%.

**Check your understanding.** A test is 99% accurate and 1% of people are sick. You test positive. What is P(sick)?

<details><summary>Show answer</summary>

Take 10,000 people.
1. Sick: 1% = 100. The test catches 99% of them: 99 true positives.
2. Healthy: 9,900. The test is wrong on 1%: 99 false positives.
3. Positives in total: 99 + 99 = 198.
4. P(sick | positive) = 99 / 198 = **50%**.

Same thing in the formula: 0.99 x 0.01 / (0.99 x 0.01 + 0.01 x 0.99) = 0.0099 / 0.0198 = 0.5.
</details>

**Code**

```python
from rhystic_math import bayes_posterior

print(bayes_posterior(prior=0.01, p_pos_given_a=0.99, p_pos_given_not_a=0.01))
# 0.5
print(round(bayes_posterior(0.10, 0.80, 0.20), 2))
# 0.31
```

<sub>Adapted from upstream note 1.1.</sub>

### I.2 Linearity of expectation

$$E[X + Y] = E[X] + E[Y]$$

**Meaning.** The average of a sum is the sum of averages, even if they depend on each other.

**Application.** Expected P&L of a book = sum of each position's expected P&L.

Worked example. A book holds 1 lot of A (expected P&L 100) and 2 lots of B (expected P&L 50 per lot).
1. A: 1 x 100 = 100.
2. B: 2 x 50 = 100.
3. Book: 100 + 100 = 200.
4. It does not matter whether A and B move together. The sum of the averages is still the average of the sum.

**Check your understanding.** Randomly shuffle n cards. How many cards do you expect to land in their own original spot?

<details><summary>Show answer</summary>

1. Give each card an indicator: 1 if it is in its own spot, 0 if not.
2. Each card lands in its own spot with probability 1/n, so its expected indicator is 1/n.
3. The indicators are dependent, but linearity does not care.
4. Sum over n cards: n x 1/n = **1**. For any n.
</details>

**Code**

```python
from rhystic_math import expected_fixed_points, expected_portfolio_pnl

print(expected_fixed_points(52))
# 1.0
print(expected_portfolio_pnl([1, 2], [100.0, 50.0]))
# 200.0
```

<sub>Adapted from upstream note 1.2.</sub>

### I.3 Variance

$$\mathrm{Var}(X) = E[X^2] - \left(E[X]\right)^2$$

**Meaning.** How widely outcomes spread around the average.

**Application.** $\mathrm{Var}(X+Y) = \mathrm{Var}\ X + \mathrm{Var}\ Y + 2\ \mathrm{Cov}(X,Y)$ is why diversification works.

Worked example. Two assets, each with variance 0.04 (20% volatility), covariance 0.02 (correlation 0.5). Hold half of each.
1. Variance of the plain sum: 0.04 + 0.04 + 2 x 0.02 = 0.12.
2. Half of each scales variance by 0.5 x 0.5 = 0.25: 0.25 x 0.12 = 0.03.
3. Volatility of the mix: square root of 0.03 = 17.3%, less than the 20% of either asset alone.
4. If the covariance were 0 the mix would be 14.1%. Lower correlation, bigger saving.

**Check your understanding.** What is the variance of one fair die roll?

<details><summary>Show answer</summary>

1. E[X] = (1+2+3+4+5+6) / 6 = 3.5.
2. E[X squared] = (1+4+9+16+25+36) / 6 = 91/6 = 15.1667.
3. Var = 91/6 - 3.5 squared = 15.1667 - 12.25 = 2.9167 = **35/12, about 2.92**.
</details>

**Code**

```python
from rhystic_math import variance, variance_of_sum

print(round(variance([1, 2, 3, 4, 5, 6]), 2))
# 2.92
print(round((0.25 * variance_of_sum(0.04, 0.04, 0.02)) ** 0.5, 3))
# 0.173
```

<sub>Adapted from upstream note 1.3.</sub>

### I.4 Total expectation

$$E[X] = E\big[\ E[X \mid Y]\ \big] = \sum_y P(Y=y)\ E[X \mid Y=y]$$

**Meaning.** Average over scenarios, weighted by how likely each one is.

**Application.** Price a trade by weighting its payoff in each market regime.

Worked example. A trade makes +10 in a calm regime (70% likely) and loses 20 in a stressed regime (30% likely).
1. Calm: 0.7 x 10 = 7.
2. Stressed: 0.3 x (-20) = -6.
3. Expected payoff: 7 - 6 = 1.

**Check your understanding.** How many rolls of a die do you expect until the first 6?

<details><summary>Show answer</summary>

Let E be the answer. Condition on the first roll.
1. With probability 1/6 it is a 6 and you used 1 roll.
2. With probability 5/6 you used 1 roll and start over: 1 + E.
3. E = 1/6 x 1 + 5/6 x (1 + E) = 1 + 5/6 E.
4. So E/6 = 1 and E = **6**. In general, 1/p.
</details>

**Code**

```python
from rhystic_math import expected_trials_until_success, total_expectation

print(expected_trials_until_success(1 / 6))
# 6.0
print(total_expectation([0.7, 0.3], [10, -20]))
# 1.0
```

<sub>Adapted from upstream note 1.4.</sub>

### I.5 Key distributions

$$\text{Geometric: } E = \frac{1}{p} \qquad \text{Poisson: } P(k) = \frac{\lambda^k e^{-\lambda}}{k!} \qquad \text{Normal: } 68\% \ /\  95\% \ /\  99.7\%$$

**Meaning.** The shapes randomness usually takes.

**Application.** Poisson for order arrivals. Normal for returns, but real returns have fatter tails.

Worked example. Orders arrive at 3 per second on average (Poisson, lambda = 3).
1. Chance of exactly 2 orders in a second: 3 squared x e^-3 / 2 = 9 x 0.0498 / 2 = 0.224.
2. Chance of at most 2: P(0) + P(1) + P(2) = 0.0498 + 0.1494 + 0.2240 = 0.423.
3. For returns, a normal says 99.7% of days fall within 3 standard deviations. Real markets break that more often than the normal predicts.

**Check your understanding.** How many rolls do you expect until you have seen all 6 faces?

<details><summary>Show answer</summary>

Coupon collector. Wait for each new face in turn.
1. First new face: p = 6/6, wait 1 roll.
2. Second: p = 5/6, wait 6/5 = 1.2 rolls.
3. Third: 6/4 = 1.5. Fourth: 6/3 = 2. Fifth: 6/2 = 3. Sixth: 6/1 = 6.
4. Total: 1 + 1.2 + 1.5 + 2 + 3 + 6 = **14.7**. Same as 6 x (1 + 1/2 + 1/3 + 1/4 + 1/5 + 1/6).
</details>

**Code**

```python
from rhystic_math import coupon_collector_expectation, poisson_pmf, normal_coverage

print(round(coupon_collector_expectation(6), 1))
# 14.7
print(round(poisson_pmf(2, 3.0), 3), [round(normal_coverage(k), 3) for k in (1, 2, 3)])
# 0.224 [0.683, 0.954, 0.997]
```

<sub>Adapted from upstream note 1.5.</sub>

### I.6 Standard error

$$
SE = \frac{\sigma}{\sqrt{n}}
$$

**Meaning.** How uncertain an average is.

**Application.** It tells you if your average trade is really above zero.

Worked example: a bot makes 0.2% per trade on average. One trade has a standard deviation of 2%. After 100 trades:

1. $SE = 0.02 / \sqrt{100}$
2. $SE = 0.02 / 10 = 0.002$, which is 0.2%.
3. The average (0.2%) is only one standard error from zero. That is not convincing yet.

**Check your understanding.** To halve the error, how much more data do you need?

<details><summary>Show answer</summary>

4x the data. $SE \propto 1/\sqrt{n}$, so $SE/2$ needs $\sqrt{n'} = 2\sqrt{n}$, which means $n' = 4n$. With $\sigma = 0.02$: $n = 100$ gives 0.002, $n = 400$ gives 0.001.

</details>

**Code**

```python
from rhystic_math import standard_error

print(standard_error(0.02, 100))  # 0.002
print(standard_error(0.02, 400))  # 0.001  (4x data, half the error)
```

<sub>Adapted from upstream note 2.1.</sub>
