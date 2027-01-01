# European models and volatility surfaces v1.2

These methods in rhystic_math.derivatives operate on synthetic or caller-provided price panels. Rates are annual continuous decimals and time is in years. Parameters are risk-neutral. A calibrated price does not estimate the underlying's expected return. Reject unconverged fits.

## Jumps

merton_jump conditions on a Poisson count. Conditional log variance is diffusion variance times maturity plus count times squared log jump deviation. The forward is multiplied by exp(nm - λT(exp(m)-1)), where m is mean log jump plus half log jump variance. This correction preserves the unconditional forward. To bound the uncomputed part of either payoff, use the sum of discounted forward times the upper tail under the tilted mean λT exp(m) and discounted strike times the ordinary Poisson tail. This bound covers truncation only. See [Kohn on Merton's model](https://math.nyu.edu/~kohn/cont-time-finance/section10.pdf). The independent test inverts the compound characteristic function without conditioning on counts.

## Stochastic variance

heston accepts initial variance, long-run variance, mean reversion speed, volatility of variance and shock correlation in that order. QuantLib's HestonProcess takes speed **before** long-run variance. Both variance parameters are squared volatility. Zero volatility of variance gives the exact deterministic integrated-variance limit.

Damped Fourier inversion at imaginary shift minus one half uses a matched Gaussian as a control. The complex log is evaluated using a real log1p and a phase near unity. Without this step the low volatility-of-variance test at 1e-5 could not resolve the integral. The absolute quadrature estimate describes numerical integration alone. Unresolved quadrature and violations of price bounds raise. The Feller diagnostic reports whether twice speed times long-run variance dominates squared volatility of variance. A false diagnostic does not itself prohibit analytic pricing.

fit_heston uses a local bounded five-parameter least-squares solve on 3–8 maturities by 4–10 strikes. It minimizes unweighted call price errors and reports residuals. Validation checks call bounds, vertical and butterfly conditions, plus calendar order for flat forwards only. Bound hits, high scaled Jacobian condition or excessive maximum error prevent convergence. A single start cannot establish global identification. See [Cui et al. on Heston calibration](https://arxiv.org/abs/1511.08718). Tests compare 24 prices to QuantLib at absolute 2e-7 and reconstruct a separate QuantLib panel, reserving an intermediate maturity and strike for a 1e-5 price check.

## SABR

sabr_vol evaluates the [Hagan et al.](https://lesniewski.us/papers/published/ManagingSmileRisk.pdf) positive-forward lognormal expansion with a second-order near-zero ratio and reflected negative branch. alpha is an initial scale, beta an elasticity, nu volatility of that scale and rho the shock correlation. Use only within an independently checked smile region. fit_sabr fixes beta and returns per-strike errors in annual fractional Black volatility. The Jacobian scales perturbations in positive parameters relatively. A flat beta-one smile can fit almost perfectly while leaving rho unidentified. The flat control is rejected. QuantLib tests cover beta 0, 0.5 and 1, with absolute volatility agreement at 1e-12 on the selected grid.

## SSVI and local volatility

ssvi_grid takes log strike over forward k, ATM total variance θ and shape φ = η / sqrt(θ(1+θ)). Total variance is θ times (1 + ρφk + sqrt((φk+ρ)²+1-ρ²)) / 2. For positive η, the derivative of θφ divided by φ equals 1/(2(1+θ)). The cap η²(1+|ρ|) ≤ 4 implies the sufficient wing and curvature restrictions in [Gatheral and Jacquier, Corollary 4.1](https://arxiv.org/abs/1204.0646). Zero η is a flat smile. Total variance between supplied ATM knots is linear and strictly increasing. No time extrapolation is performed.

For w(k,t) the density factor is g = (1 - k w_k/(2w))² - w_k²(1/w + 1/4)/4 + w_kk/2. Local variance equals w_t/g under deterministic proportional carry. Use a right-hand time derivative at internal knots and a left-hand derivative at the final knot. A small or negative denominator fails. Comparing time and strike differences of normalized Black calls at six off-knot locations checks the local volatility formula independently, allowing relative 2e-6 for numerical differencing.

fit_ssvi requires a positive rectangular panel with two nodes on either side of an exact ATM column. It estimates a common shape at observed ATM anchors. It rejects discrete quote arbitrage before fitting. Assumed smoothness and the modeled wings still require testing against bid and ask data. No static check guarantees profitable hedging.
