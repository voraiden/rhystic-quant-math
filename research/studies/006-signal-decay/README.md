# Signal delay and loss of information

Status: draft. Simulation only. Prespecified before running.

Hypothesis: if conditional log returns are positively related to a persistent stationary observable, a stale ranking loses predictive association as entry is delayed. Independent returns provide a negative control. A possible economic mechanism is gradual incorporation of public information. This simulated mechanism supplies no evidence about market behavior.

Use 64 synthetic assets with independent standard normal AR(1) scores, persistence 0.7, innovations scaled to unit stationary variance. A score at the close of t is available before the next close. Return from t+1 to t+2 is 0.01 times an independent standard normal shock plus 0.001 times the score for the positive design, with the signal term omitted for the control. Reuse shocks and states across designs. Fix seed 137. Generate 512 evaluation dates. No tuning or training. Compare one-period forward return ranks at delays 1, 2, 4 and 8. Use 10 Bartlett lags and 95% Bonferroni-normal intervals for eight mean ICs. Report all results.

Population Spearman correlation under the Gaussian model is six over pi times arcsine of half the Pearson correlation. The Pearson correlation at delay d equals 0.7 to power d−1 times the coefficient divided by the square root of innovation variance plus coefficient squared. Expect positive IC at delay 1 for the positive design and no detectable control IC. The population curve decreases. Sample estimates can vary. Flag any population correlation outside its simultaneous interval. No claims about transaction costs, profitability or empirical signals.

## Results

| Delay | Control mean | Signal mean | Population signal | Adjusted signal interval |
|---:|---:|---:|---:|---:|
| 1 | −0.00812 | 0.08354 | 0.09506 | [0.06936, 0.09773] |
| 2 | −0.00873 | 0.05479 | 0.06653 | [0.04213, 0.06746] |
| 4 | −0.00706 | 0.02420 | 0.03259 | [0.00835, 0.04005] |
| 8 | −0.00708 | 0.00043 | 0.00783 | [−0.01474, 0.01559] |

Every control interval included zero. The eight-period delayed signal was also indistinguishable from zero under this rule. All intervals covered the population values in this draw. Mean sample rank correlation can differ systematically from population correlation in finite cross sections. A single draw does not validate interval coverage. The delays share observations, and a comparison of two delays would require paired inference.

Reproduce with the adjacent run.py after editable installation. See [all estimates](results.json), [Gaussian copulas](https://www.columbia.edu/~mh2078/QRM/Copulas.pdf), [Spearman correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html) and [HAC estimation](https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_hac.html).
