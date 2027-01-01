# Numerical exercise engines v1.1

Use rhystic_math.derivatives for vanilla equity, ETF or index options with positive prices and a lognormal process. Prices are per unit of underlying. Year fractions and flat continuously compounded annual rate and yield use the caller's consistent clock. Volatility is annual fractional. A small refinement gap is a resolution check at the supplied tolerance. It cannot rule out common truncation or model error. Reject unconverged results.

## Lattice

trinomial composes two equal [CRR](https://doi.org/10.1016/0304-405X(79)90015-1) half steps. With a risk-neutral up probability p, the resulting probabilities of up, unchanged and down are p², 2p(1-p) and (1-p)². Exercise takes place on full steps only. An American holder may exercise immediately. A Bermudan schedule starts one period after valuation and includes expiry. Both refinement levels use the identical Bermudan schedule. Nonpositive transition probabilities fail explicitly.

## Finite differences

finite_difference uses a centered uniform grid in log spot. The drift is r minus yield minus half variance. Two implicit half steps damp the payoff kink after expiry and cash discontinuities. Elsewhere the Crank-Nicolson average is used. The solver refuses unresolved drift. American values solve a complementarity problem at each step. The smaller of the exercise gap and continuation residual must vanish. Switch the corresponding tridiagonal rows between exercise and continuation and solve again until this condition holds. See [Reisinger and Witte](https://arxiv.org/abs/1012.4976).

For each declared cash dividend on a coarse time node, evaluate the post-event surface at the larger of zero and pre-event spot less the cash amount. Compare with immediate exercise before the event when applicable. Far-field boundaries approximate asymptotic values, with discounted cash subtracted at high spot. Very large payouts or near-boundary option values require an independent domain study. This convention does not adjust deliverables or forecast assignment.

## Simulation

least_squares_mc uses independent spawned PCG64 streams. With multiple dates, fit a polynomial continuation value to discounted cash flows on in-the-money states. Standardize the state using training means and scales. Apply the fixed policy to the second stream. With one date this reduces to ordinary European Monte Carlo. See [Longstaff and Schwartz](https://doi.org/10.1093/rfs/14.1.113).

The normal interval describes valuation noise conditional on one learned policy. It omits regression uncertainty and the effect of the exercise grid. Convergence requires a positive standard error, at least 30 positive observations and a conditional 95% half-width within tolerance. Do not interpret a learned policy price as guaranteed optimal. A simulation with no observed positive payoffs cannot certify zero value.

## Independent comparisons

tests/test_early_exercise.py checks six cases against a QuantLib 900 by 1200 finite-difference reference, including negative rates, early exercise and fixed cash payments. The absolute 0.004 tolerance is less than half a cent for the chosen 100 strike. Additional European checks use the analytic price. A Monte Carlo comparison allows four standard errors plus 0.06 for stopping policy approximation, roughly one percent of that specific monthly put premium.

For the monthly put at spot and strike 100, one year, 5 percent rate, zero yield and 20 percent volatility, a 1200-step tree gave 6.04243. The independent simulation at seed 415 with 60000 learning paths and 60000 valuation paths gave 6.01772 with conditional standard error 0.03012. This is a reproducible pricing example only.
