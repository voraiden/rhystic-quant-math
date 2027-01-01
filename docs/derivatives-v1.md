# Derivatives reference API v1

Import rhystic_math.derivatives explicitly. This separate Python interface has no autonomous execution permissions. See [accounting cases](../integrations/v1/accounting.json) for synthetic cross-system checks. All financial amounts use one currency per call. Use decimal strings for settlement, floats for research and signed integers for contract counts. Do not post these examples to a ledger.

## Futures

tick_value multiplies the tick by the monetary multiplier. settlement takes two on-grid settlements and marks each contract before differencing, rounding currency ties away from zero. Compare [CME money calculations, standard method](https://www.cmegroup.com/clearing/files/CME-Money-Calculations-Futures-and-Options.pdf). Special notional rounding, intraday trades, exchange exceptions and FX need separate conventions. Signed notional can invert for negative prices. carry_curve uses continuous storage and convenience yields. A residual from modeled cost of carry can reflect omitted constraints. Nonpositive quotes have no log implied rate.

continuous links a complete time by contract panel in chronological order. Calendar deadlines are supplied from instrument metadata. Released volume or open interest may move a switch earlier. The old contract earns the settlement change on switch day. Difference adjustment shifts future quotes by the accumulated old minus new spread, preserving past features. Ratio adjustment requires positive quotes throughout. Raw and adjusted quotes are separate from the currency P&L series. Returns divide by constant positive collateral. This idealized calculation excludes fills and costs.

futures_risk uses absolute point shocks and additive margin, without offsets or liquidations. target_contracts floors the smaller of two limits using exact decimal ratios of the supplied numbers. The annual volatility input is in points and the target is fractional. Neither function models a broker margin engine.

## European options

```python
from rhystic_math import derivatives as d
quote = d.price("black76", "call", 100., 105., .5, .03, .20)
fit = d.implied("black76", "call", 100., 105., .5, .03, quote["price"])
assert abs(fit["volatility"] - .20) < 1e-10
```

Use years on ACT/365, annual continuous rates and prices per underlying unit. bsm grows spot at rate minus continuous yield. black76 fixes a positive futures quote. Both discount a lognormal payoff with fractional volatility. bachelier discounts a Gaussian payoff with absolute price volatility per square root year and permits negative forwards and strikes. See [Black and Scholes](https://doi.org/10.1086/260062), [Black](https://doi.org/10.1016/0304-405X(76)90024-6) and [Choi et al.](https://arxiv.org/abs/2104.08686). Use the corresponding settlement conventions before applying these models to a contract.

implied uses a bracketed Brent solve and checks the price residual. A quote equal to the rounded intrinsic bound returns zero with boundary set, which does not identify the original volatility. The surface routine rejects those quotes and checks vertical spread bounds, convexity and nondecreasing total variance only at common nodes on a flat forward. Its expiry by strike grid is suitable for plotting. This is a necessary diagnostic, with no guarantee between nodes or across changing forwards. See [Gatheral and Jacquier](https://arxiv.org/abs/1204.0646).

greeks reports delta, gamma and speed as first through third price derivatives in spot or forward units. Vega and volga are first and second volatility derivatives. Vanna differentiates delta in volatility and zomma differentiates gamma. Rho differentiates price in the annual rate holding spot or the supplied forward fixed. Theta, charm, color and veta differentiate price, delta, gamma and vega in elapsed years. Singular limits at expiry or zero volatility raise errors. reprice aggregates signed exposure times multipliers. Its theta_day divides by 365. rho_point and lognormal vega_point divide by 100. Normal vega_point is per price unit. Scenario shifts are absolute, including elapsed years. Each maturity must remain nonnegative. Multiple forward expiries require separate calls.

payoff evaluates a common European expiry on nonnegative prices. Signed shares can be added at a known basis. Linear interpolation of sign changes between strikes determines breakevens. Flat zero intervals include their endpoints. Null tail bounds are unbounded within this model. These bounds exclude assignment, pin risk, liquidity, financing and settlement failures. No bound applies to calendars or early exercise.

## Evidence

Run pytest with the dev and reference extras. The seeded QuantLib comparison covers 600 prices at absolute 2e-12 or relative 2e-11, allowing for different normal-tail evaluations. Five-point stencils check all sensitivities at smooth interior points with absolute 1e-9 or relative 1e-7 to allow differencing error. Decimal cash cases are exact. No market forecast or execution result follows from these checks.
Version 1.1 adds [numerical exercise engines](exercise.md) for spot options.
Version 1.2 adds [jumps, stochastic variance, smile fitting and local volatility](smile.md).
