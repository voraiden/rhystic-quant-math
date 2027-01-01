# Signal delay and loss of information

Status: draft. Simulation only. Prespecified before running.

Hypothesis: if conditional log returns are positively related to a persistent stationary observable, a stale ranking loses predictive association as entry is delayed. Independent returns provide a negative control. A possible economic mechanism is gradual incorporation of public information. This simulated mechanism supplies no evidence about market behavior.

Use 64 synthetic assets with independent standard normal AR(1) scores, persistence 0.7, innovations scaled to unit stationary variance. A score at the close of t is available before the next close. Return from t+1 to t+2 is 0.01 times an independent standard normal shock plus 0.001 times the score for the positive design, with the signal term omitted for the control. Reuse shocks and states across designs. Fix seed 137. Generate 512 evaluation dates. No tuning or training. Compare one-period forward return ranks at delays 1, 2, 4 and 8. Use 10 Bartlett lags and 95% Bonferroni-normal intervals for eight mean ICs. Report all results.

Population Spearman correlation under the Gaussian model is six over pi times arcsine of half the Pearson correlation. The Pearson correlation at delay d equals 0.7 to power d−1 times the coefficient divided by the square root of innovation variance plus coefficient squared. Expect positive IC at delay 1 for the positive design and no detectable control IC. The population curve decreases. Sample estimates can vary. Flag any population correlation outside its simultaneous interval. No claims about transaction costs, profitability or empirical signals.
