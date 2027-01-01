# Open questions

Initial list, AI-drafted. None is investigated unless linked.

1. Do the implementations agree with independent references across their full input ranges? Checked on test
   inputs only ([audit registry](../docs/audit-registry.md)).
2. How accurate are the finite-sample critical values across lag choices, not only sample sizes?
3. How much power does the deflated Sharpe ratio give up? [Study 002](studies/002-sharpe-significance/README.md)
   measured false positives only.
4. How far do parametric VaR and shortfall understate heavy-tailed risk?
5. Should `sharpe_p_value` use a t distribution? It is slightly lenient in short samples.
6. How should direct Python calls treat NaN? Many functions still pass it through; the AI boundary rejects it.
