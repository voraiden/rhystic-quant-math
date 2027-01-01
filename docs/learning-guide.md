# Maintainer learning guide

Written by Claude for the maintainer. Reading it does not make any of this your work. Use it to learn the
ideas well enough to check them, then record what you derived or tested yourself in
[contributions](contributions.md).

Work through one section at a time: read, predict the answer to the exercise, run it, explain any gap.

## 1. A test that passes is not proof
The inherited tests passed while the audit found defects in 50 or more functions. A test only covers the
inputs someone thought of. The audit compared with a method that does not share the code: a library, numerical
integration, finite differences or simulation.
**Exercise:** read `tests/test_reference.py` for one function and say what it would fail to notice.

## 2. Floating point
`E[X^2] - E[X]^2` subtracts two nearly equal large numbers. For 1e9+1, 1e9+2, 1e9+3 it returned 0.
`E[(X-E[X])^2]` subtracts first and keeps the digits.
**Exercise:** compute both in Python for offsets 1e3, 1e6, 1e9.

## 3. Sharpe significance
t = SR x sqrt(T), with SR and T in the same period. It assumes independent returns with stable variance.
With autocorrelation 0.3 [study 002](../research/studies/002-sharpe-significance/README.md) found false
positives near 15% that more data did not fix.
**Exercise:** derive the variance of a mean of AR(1) terms and compare with that 15%.

## 4. Picking the best of many
The maximum of N noise Sharpes grows roughly like sqrt(2 ln N). The deflated Sharpe ratio moves the hurdle to
that expected maximum. It depends on an honest N.
**Exercise:** why did it pass none of the skill-free winners, and what would you measure to learn what it costs?

## 5. Covariance matrices
A covariance matrix must be symmetric and positive semi-definite, or some portfolio has negative variance.
Inverting a nearly singular one multiplies estimation error: see
[study 003](../research/studies/003-portfolio-robustness/README.md).
**Exercise:** find the two-asset minimum-variance weights by hand as correlation approaches 1.

## 6. Stationarity and cointegration
ADF critical values depend on sample size, and testing regression residuals needs different (stricter) values,
because the regression already chose the most stationary-looking combination.
**Exercise:** simulate two independent random walks, regress, and count how often the plain ADF test is fooled.

## 7. Option pricing
Black-Scholes, a binomial tree and Monte Carlo compute one model three ways. Agreement checks the numerics,
not the model. Implied volatility is unidentifiable when the price barely changes with volatility (small vega).
**Exercise:** derive put-call parity with a dividend yield from two portfolios with equal payoffs.

## 8. Kelly
f* maximises expected log growth for *known* probabilities. With estimated ones it overbets.
**Exercise:** plot growth against f and mark 2f*.

## 9. Tail risk
Parametric VaR assumes normal returns. Historical estimates use a handful of tail points. Expected shortfall
averages beyond VaR but cannot exceed the worst loss observed.

## 10. Range volatility
High and low observed at discrete times understate the true range, so range estimators are biased low:
[study 004](../research/studies/004-volatility-estimation/README.md).

## Decisions you should be able to defend
| Decision | Reason | Cost |
|---|---|---|
| Reject instead of clipping bad input | A silent repair answers a different question | Some calls that used to return now raise |
| One metadata registry | Copies drift apart | Docstrings and registry must both be kept current |
| Block untraceable model arguments | A model invented a rate, volatility and expiry | Some legitimate conversions need restating |
| Research output kept outside the library | Model claims are unchecked | Manual step to promote anything |
