![Division IX: Computational Intelligence](../../assets/brand/divisions/computational-intelligence.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Computational Intelligence

# IX. Computational Intelligence

Classification and latent-state models, judged on data they have not seen.

Module: `rhystic_math.computational_intelligence`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `brier_score` | Mean squared error of probability forecasts for 0/1 outcomes; 0 is perfect. |
| `classification_metrics` | Confusion counts, accuracy, precision, recall and F1 for 0/1 labels. |
| `expected_duration` | Expected number of periods a regime lasts once entered: 1 / (1 - P_ii). |
| `f1_score` | F1 = 2PR / (P + R), the harmonic mean of precision and recall. |
| `fit_gaussian_hmm` | Fit a Gaussian HMM with Baum-Welch (EM). Returns (P, means, stds, log_likelihood). |
| `hmm_filter` | Filtered state probabilities P(s_t \| r_1..r_t) for a Gaussian HMM. |
| `population_stability_index` | PSI = sum (a_i - e_i) ln(a_i / e_i) over quantile bins of the reference sample. |
| `precision` | P = TP / (TP + FP): how often a 'yes' is right. Returns 0.0 if there are no 'yes'. |
| `recall` | R = TP / (TP + FN): how many real winners you catch. Returns 0.0 if none exist. |
| `stationary_distribution` | Long-run share of time spent in each state: pi P = pi. |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### IX.1 Precision, recall, F1

$$
P = \frac{TP}{TP+FP}, \qquad R = \frac{TP}{TP+FN}, \qquad F_1 = \frac{2PR}{P+R}
$$

**Meaning.** How often your "yes" is right, and how many real winners you catch.

**Application.** Use them to judge meta-labeling filters that decide take or skip. A filter with high precision skips bad trades. A filter with high recall keeps most good trades. F1 balances the two.

Worked example: the filter says "take" 10 times and is right 8 times (TP = 8, FP = 2). There were 16 good trades in total, so 8 were missed (FN = 8).

1. $P = 8 / (8 + 2) = 0.8$
2. $R = 8 / (8 + 8) = 0.5$
3. $F_1 = 2 \times 0.8 \times 0.5 / 1.3 = 0.615$

**Check your understanding.** Accuracy is 99%. Why can the model still be useless?

<details><summary>Show answer</summary>

Classes are imbalanced. If only 1% of bars are real winners, a model that always says "skip" is 99% accurate and catches zero winners: recall = 0 and F1 = 0. Accuracy rewards the common class. Look at precision, recall, F1 and the profit per taken trade instead.

</details>

**Code.**

```python
from rhystic_math import f1_score, classification_metrics

print(round(f1_score(8, 2, 8), 3))   # 0.615
m = classification_metrics([1] + [0] * 99, [0] * 100)
print(m["accuracy"], m["recall"])    # 0.99 0.0
```

<sub>Adapted from upstream note 10.4.</sub>

### IX.2 Regime models (HMM)

$$
P(s_t \mid s_{t-1}) = A, \qquad A_{ij} = P(s_t = j \mid s_{t-1} = i)
$$

**Meaning.** Hidden market states, inferred from returns.

**Application.** Switch strategies on and off by regime. For example, run trend following in a calm, trending state and sit out in a wild, choppy one.

Worked example with the transition matrix $A = \begin{pmatrix} 0.9 & 0.1 \\ 0.2 & 0.8 \end{pmatrix}$:

1. Expected stay in state 1: $1/(1 - 0.9) = 10$ bars. State 2: $1/(1 - 0.8) = 5$ bars.
2. Long-run share of time: $\pi = (2/3,\; 1/3)$, because $\pi A = \pi$.
3. Each new return updates the state probabilities with Bayes' rule (level 1).

**Check your understanding.** How do you avoid look-ahead when labeling regimes?

<details><summary>Show answer</summary>

Use filtered probabilities, P(state at t given returns up to t), never smoothed or Viterbi labels. Those use the whole sample, so each label already "knows" the future. Also fit the HMM parameters only on data before the period you trade (refit on a rolling or expanding window), and act on the label one bar later.

</details>

**Code.**

```python
from rhystic_math import stationary_distribution, expected_duration, hmm_filter

A = [[0.9, 0.1], [0.2, 0.8]]
print(stationary_distribution(A).round(3))   # [0.667 0.333]
print(expected_duration(A).round(1))         # [10.  5.]
p = hmm_filter([0.01, -0.05], [[0.9, 0.1], [0.1, 0.9]], [0.01, -0.04], [0.01, 0.03])
print(p.round(3))                            # [[0.923 0.077] [0.    1.   ]]
```

<sub>Adapted from upstream note 10.5.</sub>
