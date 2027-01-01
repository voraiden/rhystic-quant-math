![Division VII: Risk Analytics](../../assets/brand/divisions/risk-analytics.svg)

[Rhystic Math](../../README.md) / [Divisions](README.md) / Risk Analytics

# VII. Risk Analytics

How much can be lost, and what each risk measure leaves out.

Module: `rhystic_math.risk_analytics`

<!-- functions:start -->
## Functions

| Function | Purpose |
|---|---|
| `christoffersen_test` | Christoffersen independence test: do VaR exceptions cluster? (LR, chi-squared 1.) |
| `historical_expected_shortfall` | Average loss over exactly the worst (1 - confidence) fraction of observations. |
| `historical_var` | Historical value at risk: minus the empirical (1 - confidence) quantile (linear interpolation). |
| `kupiec_test` | Kupiec proportion-of-failures test of VaR coverage (likelihood ratio, chi-squared 1). |
| `max_drawdown` | Largest peak-to-trough fall of an equity curve, as a positive fraction. |
| `parametric_es` | Normal expected shortfall = sigma * phi(z) / (1 - c) * V. |
| `parametric_var` | Normal VaR = z * sigma * V (z = 1.645 at 95%; exact quantile used). |
<!-- functions:end -->

## Formula notes

The notes below are reorganised and relabelled from the upstream project (MIT); the explanations are largely upstream's. See [ATTRIBUTION.md](../../ATTRIBUTION.md).

### VII.1 VaR, ES and drawdown

$$\mathrm{VaR}_{95} = 1.645\ \sigma V, \qquad \mathrm{ES}_{95} = \frac{\sigma\ \varphi(1.645)}{0.05}\ V$$

**Meaning.** Loss on a bad day, and the average loss beyond it.

**Application.** $1M, 2% daily vol: VaR $32.9k, ES $41.3k. Max DD = largest peak-to-trough fall.
1. VaR = 1.645 x 0.02 x 1,000,000 = $32,900. On 95% of days you should lose less.
2. phi(1.645) is about 0.1031, so ES = 0.02 x 0.1031 / 0.05 x 1,000,000 = about $41.3k.
3. Max drawdown: on an equity curve 100, 120, 90, 110, 80, 130 the worst fall is from 120 to 80, which is 40/120 = 33.3%.

**Check your understanding.** Why is VaR not enough on its own?

<details><summary>Show answer</summary>

VaR says where the bad 5% starts but not how bad it gets. Two portfolios can have the same VaR and very different losses beyond it. ES (average loss past VaR) covers that, and max drawdown shows the path pain over time. The normal formula also underestimates fat tails.

</details>

**Code**
```python
from rhystic_math import parametric_var, parametric_es, max_drawdown

print(round(parametric_var(0.02, 1_000_000)))  # 32897
print(round(parametric_es(0.02, 1_000_000)))   # 41254
print(round(max_drawdown([100, 120, 90, 110, 80, 130]), 4))  # 0.3333
```

<sub>Adapted from upstream note 8.5.</sub>
