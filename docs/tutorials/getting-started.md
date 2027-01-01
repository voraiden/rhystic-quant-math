# Getting started: is this Sharpe ratio real?

A strategy's monthly Sharpe ratio is 0.2 over 36 months.

```python
import rhystic_math as rm

t = rm.sharpe_t_stat(0.2, 36)
print(round(t, 2))                                   # 1.2
```

A t-statistic of 1.2 is weak evidence. The formula t = SR × √T assumes independent, identically distributed returns.

Now suppose it was the best of 20 ideas:

```python
print(round(rm.prob_at_least_one_false_win(20), 2))  # 0.64
```

With 20 independent tests at the 5% level, a false winner appears 64% of the time even if nothing works.

**Next:** run `python examples/selection_bias.py`, then read [Research Methodology](../divisions/10-research-methodology.md).

**To think about:** how do autocorrelated returns change the t-statistic? Compare `sharpe_t_stat_autocorr`.
