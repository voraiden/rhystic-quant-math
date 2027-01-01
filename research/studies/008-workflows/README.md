# Six controlled financial workflows

Status: draft, prespecified synthetic checks only. Run the adjacent run.py with an editable installation. Master seed 431. Report every design. No historical prices, live feeds, trading or selection of successful seeds.

1. **Statistical arbitrage.** Generate a common log-price random walk with a stationary AR(1) residual (persistence 0.85). Fit intercept and hedge coefficient on 500 days. Use a five-lag Engle–Granger test on training data only. If rejected at 5%, fade the residual using a bounded negative hyperbolic tangent sized by training dispersion. Enter one close later, hold for one period and normalize gross exposure to at most one. Report net means with 10-lag HAC errors at 0, 5 and 20 basis points per traded side. Count initial trades and liquidation. Expect lower net means as fees rise. A stylized fixed-notional spread omits borrow fees, funding and gaps. No evidence of a tradable anomaly is claimed.
2. **Multifactor equity attribution.** Three independent centered synthetic factors drive one return series. Fit exposures on 500 dates and compare squared residuals with a market-only regression on the next 250. Expect lower residual variance for the full model. Contemporaneous factors are for explanation after the close, never for predicting same-day returns.
3. **Conditional variance.** Generate zero-mean GARCH(1,1) observations using known parameters. Compare one-step QLIKE loss to a constant variance estimated on the first 500 observations. Score 250 later observations, fixing all coefficients. The model has an oracle advantage. Expect a lower mean loss but report uncertainty.
4. **Portfolio construction.** Use the four prespecified trading costs from examples/rebalance.py. Check budget, turnover, cost and optimality against the two-asset closed form. Inputs are assumed forecasts. Expect no trade at the largest fee.
5. **Hedging.** Simulate 4,096 one-year zero-rate lognormal paths, 52 intervals, 20% volatility. Sell a European call at its analytical value. Compare the dispersion of terminal hedging errors for no hedge and weekly delta hedging. Include a separate one-basis-point stock fee case, with initial purchase and liquidation. Expect smaller dispersion under hedging and a lower mean after fees.
6. **Execution cost.** Fixed synthetic buy fills for 80% of a decision. Separate realized slippage and unfilled opportunity cost. Raise the final mark while leaving fills unchanged. Expect the exact change in shortfall to equal remaining shares times the mark change.

For paired time series report mean differences and Bartlett standard errors, using lags 10. A descriptive interval alone cannot establish a trading advantage. Each experiment is reported separately. No joint discovery claim or tuning.

## Results

Run `python research/studies/008-workflows/run.py`. Inspect the [machine-readable record](results.json) for all scenarios, parameters and standard errors.

| Workflow | Result and interpretation |
|---|---|
| Spread | Training gate passed. Mean daily synthetic P&L per unit of fixed capital was 5.34, 3.91 and −0.40 bp at 0, 5 and 20 bp per side. HAC standard errors were 1.02, 1.04 and 1.16 bp. The largest-cost result was inconclusive. Costs use changes in target notional, as for reset exposures. Cash equity trades would also have to account for drift. |
| Attribution | Three-factor residual RMSE was 0.00598 versus 0.00902 for one factor. The additional exposures were deliberately present in the generator. |
| Variance | Mean QLIKE difference was −0.244 with HAC error 0.135. A two-sided normal interval includes zero despite supplying the true parameters. |
| Allocation | First-asset weights were 0.70, 0.70, 0.60 and 0.50. The highest fee eliminated trading. |
| Hedge | Standard deviation fell from 13.14 unhedged to 0.925 hedged. Average stock fees of 0.0334 per option reduced mean hedged P&L from −0.0088 to −0.0422. Hedging reduced dispersion and retained discretization risk. |
| Fills | A 0.30 increase in the mark raised shortfall from 51 to 111 currency units on 200 unfilled shares. Filled cost stayed 31. |
