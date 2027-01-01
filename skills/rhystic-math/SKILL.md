---
name: rhystic-math
description: Quantitative finance mathematics with tested Python functions. Use when computing or explaining statistics, option prices, portfolio sizing, risk measures, execution costs or backtest validity, or when tutoring these topics.
---

# Rhystic Math

Package `rhystic_math` (NumPy and SciPy). MCP server `rhystic-math`, command `rhystic-mcp`.

## Computing
1. Call the matching MCP tool, or import from `rhystic_math` and run it. Do not estimate numbers.
2. Find the function by division: `docs/divisions/README.md`.
3. Report each number with the function, its inputs and the assumption that matters most.

| Question | Division module |
|---|---|
| Odds, expectation, sampling error | `foundations` |
| Linear algebra, optimisation | `mathematical_methods` |
| Regression, stationarity, volatility | `financial_econometrics` |
| Random paths, Ito | `stochastic_systems` |
| Options, factor models | `asset_pricing` |
| Allocation, sizing | `portfolio_science` |
| VaR, shortfall, drawdown | `risk_analytics` |
| Spread, impact, execution | `market_dynamics` |
| Classifiers, hidden Markov | `computational_intelligence` |
| Is it luck? Backtest validity | `research_methodology` |

## Tutoring
Follow `data/tutor-prompt.txt`.

## Limits
Educational, not financial advice. Most functions are tested but not independently verified; see `docs/verification.md`. Show your working if a formula looks wrong.
