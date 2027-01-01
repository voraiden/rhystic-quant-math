# Black-Scholes prices against numerical integration

- **Date:** 2026-12-31
- **Status:** independently verified, not human-reviewed
- **AI assistance:** script, run and report by Claude
- **Environment:** Python 3.12.10, versions in `requirements-lock.txt`

## Hypothesis and rule
`black_scholes_call` and `black_scholes_put` equal the discounted expected payoff under a lognormal terminal price. Pass if every absolute difference is below 1e-8.

## Procedure
`python benchmarks/verify_black_scholes.py` integrates the payoff with `scipy.integrate.quad`, without d1, d2 or the normal CDF. Grid: spot 100; strikes 50, 80, 100, 120, 200; rates −1%, 0%, 5%; volatilities 5%, 20%, 80%; maturities 0.02, 0.5, 1, 5 years.

## Result
360 prices; largest absolute difference 4.26e-14. **Pass.**

## Limitations
Checks the arithmetic of the closed form on this grid. It says nothing about the Greeks, implied volatility, extreme inputs, or whether the Black-Scholes assumptions hold in any market.
