# Can a simple rate model beat persistence?

Status: draft. Historical forecast comparison. Design frozen before reading the held-out values.

## Hypothesis and rationale

Short rates may adjust toward a longer-run mean as monetary policy changes. Test whether an expanding autoregression of order one with intercept lowers mean absolute one-quarter forecast error relative to carrying the most recent rate forward. An estimated intercept may be unstable across monetary regimes.

## Data

Use the three-month Treasury bill rate field tbilrate, measured in annual percentage points, from statsmodels 0.15.0 macrodata. The [dataset notes](https://www.statsmodels.org/stable/datasets/generated/macrodata.html) designate the data public domain. Skipper Seabold compiled the series from FRED. Use all 203 quarterly records from 1959Q1 through 2009Q3. This retrospective vintage cannot establish a real-time trading opportunity. No trading, transaction cost or return calculation is implied.

## Prespecified evaluation

Hold out the final 40 quarters (1999Q4 through 2009Q3). At each forecast origin assume all quarterly rates through the prior quarter have been released. Fit level on lagged level with an intercept by ordinary least squares, expanding the window after each outcome is observed. The two rules, horizon and test are fixed before scoring. No hyperparameter search. Store a digest of the ordered input and every forecast. Compare each fitted coefficient with an independent statsmodels OLS calculation to absolute tolerance 1e-10.

Define loss difference as absolute autoregression error minus absolute persistence error. Assess its mean with a two-sided 95% normal interval using four Bartlett HAC lags, no small-sample correction. Require the upper endpoint below zero to support improvement. Report both MAE and RMSE, the interval and the decision regardless of outcome. Flag any missing quarter, duplicate or nonfinite input. With 40 errors and potentially changing regimes, inference is approximate. Future changes must treat this evaluation set as seen.

## Historical results

| Forecast | MAE | RMSE |
|---|---:|---:|
| AR(1) | 0.44574 | 0.59356 |
| Persistence | 0.39875 | 0.54346 |

Both errors are annual percentage points. The AR model had 0.04699 points higher mean absolute error. The 95% HAC interval for the difference was [−0.03898, 0.13296]. **The prespecified rule found no evidence of improvement.** The interval also includes zero, so this sample cannot establish superiority of persistence.

All 40 coefficient estimates passed the independent OLS comparison and the HAC error matched statsmodels. See [quarterly forecasts and observations](results.json). Run `python research/studies/007-bill-forecasts/run.py` with the development extras. A rerun verifies the data hash and stored interval. The holdout is now spent.
