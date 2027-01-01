"""Reference checks: each function against a method that does not share its implementation.

A function counts as "verified against reference" only if it is named in a
``@verifies`` decorator here. Written by Claude; not reviewed by a person.
"""

import itertools
import math

import numpy as np
import pytest
from scipy import integrate, linalg, optimize, stats

import rhystic_math as rm

statsmodels = pytest.importorskip("statsmodels")
import statsmodels.api as sm  # noqa: E402
import statsmodels.tsa.stattools as smts  # noqa: E402
from sklearn import metrics  # noqa: E402
from sklearn.covariance import LedoitWolf  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402
from statsmodels.stats.diagnostic import acorr_ljungbox  # noqa: E402
from statsmodels.stats.multitest import multipletests  # noqa: E402
from statsmodels.tsa.adfvalues import mackinnoncrit  # noqa: E402

RNG = np.random.default_rng(20261231)
X = RNG.normal(0.0005, 0.01, 300)
Y = 0.6 * X + RNG.normal(0, 0.005, 300)
R = RNG.normal(0.001, 0.02, (250, 4))
S4 = np.cov(R, rowvar=False)
W = np.array([0.4, 0.3, 0.2, 0.1])


def verifies(*names, method):
    def mark(fn):
        fn.verifies, fn.method = names, method
        return fn
    return mark


def close(a, b, rel=1e-9, abs_=1e-12):
    assert np.asarray(a, float) == pytest.approx(np.asarray(b, float), rel=rel, abs=abs_)


@verifies("bayes_rule", "bayes_posterior", method="exact counting over a finite population")
def test_bayes():
    n = 1_000_000
    sick, well = n // 100, n - n // 100
    tp, fp = sick * 0.95, well * 0.02
    close(rm.bayes_posterior(0.01, 0.95, 0.02), tp / (tp + fp))
    close(rm.bayes_rule(0.95, 0.01, (tp + fp) / n), tp / (tp + fp))


@verifies("expected_sum", "expected_portfolio_pnl", "variance", "variance_of_sum", "total_expectation",
          method="brute-force enumeration of a joint distribution, including a large-offset case")
def test_moments():
    joint = {(1.0, 2.0): 0.2, (3.0, -1.0): 0.5, (-2.0, 4.0): 0.3}
    mean = lambda f: math.fsum(p * f(x, y) for (x, y), p in joint.items())  # noqa: E731
    mx, my = mean(lambda x, y: x), mean(lambda x, y: y)
    close(rm.expected_sum([mx, my]), mean(lambda x, y: x + y))
    close(rm.expected_portfolio_pnl([2, -1], [mx, my]), mean(lambda x, y: 2 * x - y))
    vx, vy = mean(lambda x, y: (x - mx) ** 2), mean(lambda x, y: (y - my) ** 2)
    close(rm.variance_of_sum(vx, vy, mean(lambda x, y: (x - mx) * (y - my))),
          mean(lambda x, y: (x + y - mx - my) ** 2))
    close(rm.total_expectation([0.2, 0.8], [10, -5]), 0.2 * 10 + 0.8 * -5)
    close(rm.variance([1e9 + 1, 1e9 + 2, 1e9 + 3]), 2 / 3)
    close(rm.variance(X.tolist()), np.var(X))


@verifies("expected_fixed_points", method="exhaustive enumeration of permutations")
def test_fixed_points():
    for n in (1, 4, 7):
        counts = [sum(i == v for i, v in enumerate(p)) for p in itertools.permutations(range(n))]
        close(rm.expected_fixed_points(n), np.mean(counts))


@verifies("geometric_pmf", "poisson_pmf", "poisson_cdf", "normal_coverage", "expected_trials_until_success",
          "coupon_collector_expectation", method="scipy.stats, numerical integration and series summation")
def test_distributions():
    close(rm.geometric_pmf(4, 0.3), stats.geom.pmf(4, 0.3))
    direct = [math.exp(-3.5) * 3.5**k / math.factorial(k) for k in range(8)]
    close(rm.poisson_pmf(5, 3.5), direct[5])
    close(rm.poisson_cdf(7, 3.5), sum(direct))
    for k in (1e-12, 1.0, 2.5):
        close(rm.normal_coverage(k), integrate.quad(stats.norm.pdf, -k, k)[0], rel=1e-9, abs_=0)
    close(rm.expected_trials_until_success(0.2), sum(k * 0.8 ** (k - 1) * 0.2 for k in range(1, 500)))
    n = 6
    close(rm.coupon_collector_expectation(n), sum(1 / (1 - i / n) for i in range(n)))


@verifies("standard_error", "sample_standard_error", "required_sample_size", method="scipy.stats.sem and inversion")
def test_standard_errors():
    close(rm.sample_standard_error(X), stats.sem(X))
    close(rm.standard_error(2.0, 64), 2.0 / 8)
    close(rm.standard_error(1.5, rm.required_sample_size(1.5, 0.01)), 0.01)


@verifies("sharpe_t_stat", "sharpe_p_value", "periods_for_t_stat", method="scipy one-sample t statistic and normal tail")
def test_sharpe_t():
    sr = X.mean() / X.std(ddof=1)
    close(rm.sharpe_t_stat(sr, X.size), stats.ttest_1samp(X, 0).statistic)
    close(rm.sharpe_p_value(0.3, 25), 2 * integrate.quad(stats.norm.pdf, 1.5, np.inf)[0], rel=1e-7)
    close(rm.sharpe_t_stat(0.3, rm.periods_for_t_stat(0.3, 2.5)), 2.5)


@verifies("sharpe_t_stat_autocorr", method="statsmodels HAC (Bartlett) standard error of the mean")
def test_sharpe_hac():
    fit = sm.OLS(X, np.ones_like(X)).fit(cov_type="HAC", cov_kwds={"maxlags": 6, "use_correction": False})
    # same long-run variance; the library scales by the ddof=1 standard deviation
    ratio = math.sqrt((X.size - 1) / X.size)
    close(rm.sharpe_t_stat_autocorr(X, 6), fit.tvalues[0] * ratio)


@verifies("ols_beta", "ols_beta_one_variable", "ols_fit", "correlation", "r_squared", "beta", "ols_factor_loadings",
          "hedge_ratio", method="statsmodels OLS and scipy.stats.linregress")
def test_regression():
    lin = stats.linregress(X, Y)
    fit = sm.OLS(Y, sm.add_constant(X)).fit()
    close(rm.ols_beta(X, Y, add_intercept=True), fit.params)
    close(rm.ols_beta_one_variable(X, Y), lin.slope)
    close(rm.ols_fit(X, Y), [lin.intercept, lin.slope, lin.rvalue**2])
    close(rm.correlation(X, Y), lin.rvalue)
    close(rm.r_squared(Y, fit.fittedvalues), fit.rsquared)
    close(rm.beta(Y, X), lin.slope)
    close(rm.hedge_ratio(Y, X), [lin.slope, lin.intercept])
    f = R[:, :3]
    close(rm.ols_factor_loadings(R[:, 3], f), sm.OLS(R[:, 3], sm.add_constant(f)).fit().params)


@verifies("prob_at_least_one_false_win", "bonferroni_alpha", "tests_for_false_win_prob", "expected_false_wins",
          method="binomial distribution, including a tiny-alpha precision case")
def test_multiple_testing():
    close(rm.prob_at_least_one_false_win(20), stats.binom.sf(0, 20, 0.05))
    close(rm.prob_at_least_one_false_win(3, 1e-18), 3e-18, abs_=0)
    close(stats.binom.sf(0, 20, rm.bonferroni_alpha(0.05, 20)), 0.05, rel=0.03)
    close(rm.prob_at_least_one_false_win(rm.tests_for_false_win_prob(0.5)), 0.5)
    close(rm.expected_false_wins(40, 0.1), stats.binom.mean(40, 0.1))


@verifies("covariance_matrix", "covariance_from_vols_corr", "portfolio_variance", "portfolio_volatility",
          "two_asset_volatility", method="numpy.cov and the sample variance of the portfolio series")
def test_covariance():
    close(rm.covariance_matrix(R), S4)
    sd = np.sqrt(np.diag(S4))
    close(rm.covariance_from_vols_corr(sd, np.corrcoef(R, rowvar=False)), S4)
    series = R @ W
    close(rm.portfolio_variance(W, S4), series.var(ddof=1))
    close(rm.portfolio_volatility(W, S4), series.std(ddof=1))
    pair = R[:, :2] @ [0.7, 0.3]
    close(rm.two_asset_volatility(0.7, sd[0], sd[1], np.corrcoef(R[:, 0], R[:, 1])[0, 1]), pair.std(ddof=1))


@verifies("is_positive_semidefinite", "condition_number", "eigen_decomposition", "pca_explained_variance",
          "pca_components", method="Cholesky, SVD and sklearn PCA")
def test_spectral():
    linalg.cholesky(S4)
    assert rm.is_positive_semidefinite(S4)
    assert not rm.is_positive_semidefinite([[1e-12, 2e-12], [2e-12, 1e-12]])
    close(rm.condition_number(S4), np.linalg.cond(S4))
    lam, q = rm.eigen_decomposition(S4)
    close(q @ np.diag(lam) @ q.T, S4)
    pca = PCA().fit(R)
    close(rm.pca_explained_variance(S4), pca.explained_variance_ratio_)
    shares, load = rm.pca_components(S4, 2)
    close(np.abs(load.T), np.abs(pca.components_[:2]))
    close(shares, pca.explained_variance_ratio_[:2])


@verifies("min_variance_weights", "mean_variance_weights", "mean_variance_weights_budget",
          "equality_constrained_quadratic", method="scipy.optimize (SLSQP) on the stated objective")
def test_optimisation():
    cov = S4 / S4.mean()
    mu = np.array([0.3, 0.2, 0.25, 0.1])
    budget = {"type": "eq", "fun": lambda w: w.sum() - 1}
    solve = lambda f, c=(): optimize.minimize(f, np.full(4, 0.25), constraints=c, method="SLSQP",  # noqa: E731
                                              options={"ftol": 1e-14, "maxiter": 500}).x
    close(rm.min_variance_weights(cov), solve(lambda w: w @ cov @ w, [budget]), rel=1e-4, abs_=1e-5)
    utility = lambda w: 0.5 * 3 * w @ cov @ w - mu @ w  # noqa: E731
    close(rm.mean_variance_weights(mu, cov, 3), solve(utility), rel=1e-4, abs_=1e-5)
    close(rm.mean_variance_weights_budget(mu, cov, 3), solve(utility, [budget]), rel=1e-4, abs_=1e-5)
    x, _ = rm.equality_constrained_quadratic(cov, mu, [[1, 1, 1, 1]], [1])
    close(x, solve(lambda w: 0.5 * w @ cov @ w - mu @ w, [budget]), rel=1e-4, abs_=1e-5)


@verifies("scaled_identity_target", "constant_correlation_target", "shrink_covariance",
          method="direct construction element by element")
def test_shrinkage_targets():
    n = 4
    close(rm.scaled_identity_target(S4), np.diag([sum(S4[i, i] for i in range(n)) / n] * n))
    corr = np.corrcoef(R, rowvar=False)
    rbar = np.mean([corr[i, j] for i in range(n) for j in range(n) if i != j])
    f = rm.constant_correlation_target(S4)
    close([f[i, j] / math.sqrt(S4[i, i] * S4[j, j]) for i in range(n) for j in range(n) if i != j], [rbar] * 12)
    close(rm.shrink_covariance(S4, f, 0.25), S4 + 0.25 * (f - S4))


@verifies("ledoit_wolf_intensity", "ledoit_wolf_covariance", method="sklearn.covariance.LedoitWolf")
def test_ledoit_wolf():
    data = RNG.normal(size=(40, 8))
    ref = LedoitWolf().fit(data)
    close(rm.ledoit_wolf_intensity(data), ref.shrinkage_)
    close(rm.ledoit_wolf_covariance(data)[0], ref.covariance_)


@verifies("taylor_approx", "sqrt_taylor", "option_pnl_taylor", method="exact functions with third-order error bounds")
def test_taylor():
    h = 0.01
    close(rm.taylor_approx(math.e, math.e, math.e, h), math.exp(1 + h), rel=0, abs_=math.e * h**3)
    close(rm.sqrt_taylor(101, 10), math.sqrt(101), rel=0, abs_=1e-4)
    price = lambda s: rm.black_scholes_call(s, 100, 0.0, 0.2, 1)  # noqa: E731
    pnl = rm.option_pnl_taylor(rm.delta(100, 100, 0.0, 0.2, 1), rm.gamma(100, 100, 0.0, 0.2, 1), 0.0, 0.5)
    close(pnl, price(100.5) - price(100), rel=0, abs_=1e-4)


@verifies("gradient_descent", "max_stable_learning_rate", "gd_converges", method="closed-form geometric iteration")
def test_gradient_descent():
    curvature, lr = 4.0, 0.3
    close(rm.gradient_descent(lambda t: curvature * t, [2.0], lr, 10)[0], 2.0 * (1 - lr * curvature) ** 10)
    limit = rm.max_stable_learning_rate(curvature)
    assert rm.gd_converges(limit * 0.999, curvature) and not rm.gd_converges(limit * 1.001, curvature)
    assert abs(rm.gradient_descent(lambda t: curvature * t, [1.0], limit * 1.01, 500)[0]) > 1e3


@verifies("lagrange_max_product", "jensen_gap", "round_trip_return", "volatility_drag_growth",
          method="grid search, simulation and log-growth")
def test_misc_calculus():
    grid = np.linspace(0, 10, 100_001)
    x, y, best = rm.lagrange_max_product(10)
    close(best, np.max(grid * (10 - grid)))
    close(rm.jensen_gap(np.square, X), np.var(X))
    close(rm.round_trip_return(0.1, -0.2, 0.05), math.expm1(sum(map(math.log1p, (0.1, -0.2, 0.05)))))
    sim = np.log1p(RNG.normal(0.001, 0.02, 2_000_000)).mean()
    close(rm.volatility_drag_growth(0.001, 0.02), sim, rel=0, abs_=5e-5)


@verifies("log_returns", "simple_returns", "annualize_vol", "deannualize_vol", "autocorrelation", "acf",
          method="numpy identities, statsmodels acf and simulation of sums")
def test_returns_and_acf():
    prices = 100 * np.exp(np.cumsum(X))
    close(rm.log_returns(prices), X[1:])
    close(rm.simple_returns(prices), np.expm1(X[1:]))
    sums = RNG.normal(0, 0.01, (200_000, 25)).sum(axis=1)
    close(rm.annualize_vol(0.01, 25), sums.std(), rel=0.01)
    close(rm.deannualize_vol(rm.annualize_vol(0.01)), 0.01)
    ref = smts.acf(Y, nlags=5, fft=False, result_object=False)
    close(rm.acf(Y, 5), ref)
    close(rm.autocorrelation(Y, 3), ref[3])


@verifies("adf_statistic", "adf_test", method="statsmodels adfuller and MacKinnon critical values")
def test_adf():
    walk = np.cumsum(RNG.normal(size=60))
    for lags in (0, 2):
        ref = smts.adfuller(walk, maxlag=lags, autolag=None, result_object=False)
        close(rm.adf_statistic(walk, lags), ref[0], rel=1e-8)
        ours = rm.adf_test(walk, lags)["crit"]
        close([ours["1%"], ours["5%"], ours["10%"]], mackinnoncrit(N=1, regression="c", nobs=59 - lags), rel=1e-4)


@verifies("mackinnon_coint_crit", "coint_test", "spread", method="statsmodels mackinnoncrit and two-step OLS")
def test_cointegration():
    ref = mackinnoncrit(N=2, regression="c", nobs=250)
    ours = rm.mackinnon_coint_crit(250)
    close([ours["1%"], ours["5%"], ours["10%"]], ref, rel=1e-3)
    b = np.cumsum(RNG.normal(size=300))
    a = 1.4 * b + RNG.normal(size=300)
    resid = sm.OLS(a, sm.add_constant(b)).fit().resid
    out = rm.coint_test(a, b)
    close(out["stat"], smts.adfuller(resid, maxlag=0, autolag=None, result_object=False)[0], rel=1e-6)
    pa, pb = np.exp(a / 100), np.exp(b / 100)
    close(rm.spread(pa, pb, 1.4), a / 100 - 1.4 * b / 100)


@verifies("mean_reversion_speed", "half_life", "half_life_from_series", method="exact deterministic decay")
def test_half_life():
    for lam in (-0.05, -0.5, -0.9):
        path = (1 + lam) ** np.arange(12)
        close(rm.mean_reversion_speed(path), lam)
        half = rm.half_life(lam)
        close((1 + lam) ** half, 0.5)
        close(rm.half_life_from_series(path), half)


@verifies("garch_next_variance", "garch_long_run_variance", "garch_variance_path", "garch_forecast",
          "garch_neg_loglik", method="explicit recursion, Monte Carlo expectation and scipy normal log-density")
def test_garch():
    w, a, b = 2e-6, 0.08, 0.9
    r = X[:50]
    path = [float(np.var(r))]
    for t in range(1, r.size):
        path.append(w + a * r[t - 1] ** 2 + b * path[-1])
    close(rm.garch_variance_path(r, w, a, b), path)
    close(rm.garch_next_variance(w, a, b, 0.01, 1e-4), w + a * 1e-4 + b * 1e-4)
    close(rm.garch_neg_loglik((w, a, b), r), -stats.norm.logpdf(r, 0, np.sqrt(path)).sum())
    long_run = rm.garch_long_run_variance(w, a, b)
    close(rm.garch_next_variance(w, a, b, math.sqrt(long_run), long_run), long_run)
    var = np.full(400_000, 4e-4)
    sim = [var.mean()]
    for _ in range(4):
        var = w + a * var * RNG.standard_normal(var.size) ** 2 + b * var
        sim.append(var.mean())
    close(rm.garch_forecast(w, a, b, 4e-4, 5), sim, rel=0.002)


@verifies("random_walk_variance", "random_walk_typical_distance", "simulate_random_walk", "brownian_increments",
          "simulate_brownian_motion", "quadratic_variation", method="exact enumeration and large-sample moments")
def test_walks():
    ends = [sum(p) for p in itertools.product((-1, 1), repeat=10)]
    close(rm.random_walk_variance(10), np.var(ends))
    close(rm.random_walk_typical_distance(10), np.std(ends))
    paths = rm.simulate_random_walk(16, 200_000, seed=1)
    assert set(np.unique(np.diff(paths[:100]))) == {-1.0, 1.0}
    close(paths[:, -1].var(), 16, rel=0.02)
    dw = rm.brownian_increments(8, 2.0, 200_000, seed=2)
    close(dw.var(), 0.25, rel=0.01)
    w = rm.simulate_brownian_motion(8, 2.0, 200_000, seed=3)
    close(w[:, -1].var(), 2.0, rel=0.02)
    close(rm.quadratic_variation(rm.simulate_brownian_motion(200_000, 2.0, 1, seed=4)[0]), 2.0, rel=0.02)


@verifies("gbm_terminal_price", "gbm_expected_price", "simulate_gbm", "gbm_log_drift", "volatility_drag",
          "ito_drift", "ito_diffusion", "ito_log_drift", method="Gauss-Hermite quadrature and large-sample moments")
def test_gbm_and_ito():
    nodes, weights = np.polynomial.hermite_e.hermegauss(80)
    expect = lambda f: float(weights @ f(nodes) / math.sqrt(2 * math.pi))  # noqa: E731
    s0, mu, sigma, t = 100.0, 0.08, 0.3, 2.0
    price = lambda z: rm.gbm_terminal_price(s0, mu, sigma, t, math.sqrt(t) * z)  # noqa: E731
    close(rm.gbm_expected_price(s0, mu, t), expect(price))
    growth = expect(lambda z: np.log(price(z) / s0)) / t
    close(rm.gbm_log_drift(mu, sigma), growth)
    close(rm.ito_log_drift(mu, sigma), growth)
    close(rm.volatility_drag(sigma), mu - growth)
    logs = np.log(rm.simulate_gbm(s0, mu, sigma, t, 4, 300_000, seed=5)[:, -1] / s0)
    close([logs.mean(), logs.var()], [growth * t, sigma**2 * t], rel=0.02)
    # f(t, x) = x^2 for dX = mu dt + sigma dW at x = 3: compare with a small-step expectation
    x, h = 3.0, 1e-5
    mean_change = expect(lambda z: (x + mu * h + sigma * math.sqrt(h) * z) ** 2 - x**2)
    close(rm.ito_drift(0.0, 2 * x, 2.0, mu, sigma), mean_change / h, rel=1e-4)
    close(rm.ito_diffusion(2 * x, sigma), expect(lambda z: ((x + sigma * math.sqrt(h) * z) ** 2 - x**2) * z) / math.sqrt(h),
          rel=1e-4)


@verifies("gamblers_ruin_win_probability", "gamblers_ruin_unfair", "simulate_gamblers_ruin",
          "doubling_strategy_ruin_probability", method="absorbing Markov chain solved as a linear system")
def test_ruin():
    def absorb(start, target, p):
        a, rhs = np.eye(target - 1), np.zeros(target - 1)
        for i in range(target - 1):
            if i + 1 < target - 1:
                a[i, i + 1] = -p
            if i > 0:
                a[i, i - 1] = -(1 - p)
        rhs[-1] = p
        return np.linalg.solve(a, rhs)[start - 1]

    close(rm.gamblers_ruin_win_probability(3, 10), absorb(3, 10, 0.5))
    for p in (0.1, 0.49, 0.5, 0.7):
        close(rm.gamblers_ruin_unfair(7, 20, p), absorb(7, 20, p), rel=1e-8)
    assert 0 <= rm.gamblers_ruin_unfair(10, 1000, 0.1) < 1e-300
    close(rm.simulate_gamblers_ruin(3, 10, 0.55, 100_000, seed=6), absorb(3, 10, 0.55), rel=0.02)
    bankroll, losses, spent, bet = 100.0, 0, 0.0, 1.0
    while spent + bet <= bankroll:
        spent, bet, losses = spent + bet, bet * 2, losses + 1
    close(rm.doubling_strategy_ruin_probability(bankroll, 1.0, 0.45), 0.55**losses)


CASES = [(100, 100, 0.05, 0.2, 1.0, 0.0), (80, 100, 0.01, 0.45, 0.25, 0.03), (130, 100, -0.01, 0.15, 2.5, 0.02)]


def _integral(S, K, r, sigma, T, q, kind):
    drift, vol = (r - q - 0.5 * sigma**2) * T, sigma * math.sqrt(T)
    kink = (math.log(K / S) - drift) / vol
    sign = 1 if kind == "call" else -1
    lo, hi = (kink, 14) if sign == 1 else (-14, kink)
    f = lambda z: sign * (S * math.exp(drift + vol * z) - K) * stats.norm.pdf(z)  # noqa: E731
    return math.exp(-r * T) * integrate.quad(f, lo, hi, epsabs=1e-13, epsrel=1e-13)[0]


@verifies("black_scholes_call", "black_scholes_put", "d1_d2", "put_from_call", "call_from_put", "parity_gap",
          "implied_vol", "digital_option_price", method="numerical integration of the lognormal payoff")
def test_black_scholes():
    for S, K, r, sigma, T, q in CASES:
        call, put = _integral(S, K, r, sigma, T, q, "call"), _integral(S, K, r, sigma, T, q, "put")
        close(rm.black_scholes_call(S, K, r, sigma, T, q), call, rel=1e-8)
        close(rm.black_scholes_put(S, K, r, sigma, T, q), put, rel=1e-8)
        close(rm.put_from_call(call, S, K, r, T, q), put, rel=1e-8)
        close(rm.call_from_put(put, S, K, r, T, q), call, rel=1e-8)
        close(rm.parity_gap(call, put, S, K, r, T, q), 0, abs_=1e-8)
        close(rm.implied_vol(call, S, K, r, T, "call", q=q), sigma, rel=1e-6)
        d1, d2 = rm.d1_d2(S, K, r, sigma, T, q)
        prob = integrate.quad(stats.norm.pdf, -14, d2)[0]
        close(rm.digital_option_price(S, K, r, sigma, T, "call", q), math.exp(-r * T) * prob, rel=1e-8)
        close(d1 - d2, sigma * math.sqrt(T))


@verifies("delta", "gamma", "vega", "theta", "rho", method="central finite differences of the integrated price")
def test_greeks():
    for S, K, r, sigma, T, q in CASES:
        for kind in ("call", "put"):
            f = lambda **kw: _integral(**{"S": S, "K": K, "r": r, "sigma": sigma, "T": T, "q": q, "kind": kind, **kw})  # noqa: E731
            d = lambda name, x, h: (f(**{name: x + h}) - f(**{name: x - h})) / (2 * h)  # noqa: E731
            close(rm.delta(S, K, r, sigma, T, kind, q), d("S", S, 1e-3), rel=1e-5, abs_=1e-7)
            close(rm.rho(S, K, r, sigma, T, kind, q), d("r", r, 1e-4), rel=1e-5, abs_=1e-6)
            close(rm.theta(S, K, r, sigma, T, kind, q), -d("T", T, 1e-4), rel=1e-5, abs_=1e-6)
        close(rm.vega(S, K, r, sigma, T, q), d("sigma", sigma, 1e-4), rel=1e-5, abs_=1e-6)
        h = 0.05
        close(rm.gamma(S, K, r, sigma, T, q), (f(S=S + h) - 2 * f() + f(S=S - h)) / h**2, rel=1e-4, abs_=1e-7)


@verifies("gamma_pnl", "breakeven_move", method="simulated delta-hedged revaluation over one day")
def test_gamma_pnl():
    S, iv, dt = 100.0, 0.2, 1 / 252
    move = rm.breakeven_move(iv, S, dt)
    gamma = rm.gamma(S, S, 0.0, iv, 1.0)
    value = lambda s, t: rm.black_scholes_call(s, 100, 0.0, iv, t)  # noqa: E731
    delta = rm.delta(S, S, 0.0, iv, 1.0)
    hedged = value(S + move, 1 - dt) - value(S, 1) - delta * move
    assert abs(hedged) < 0.02 * (0.5 * gamma * move**2)
    realised = 0.3
    move2 = realised * S * math.sqrt(dt)
    pnl = 0.5 * sum(value(S + s * move2, 1 - dt) - value(S, 1) - delta * s * move2 for s in (1, -1))
    close(rm.gamma_pnl(gamma, S, realised, iv, dt), pnl, rel=0.02)


@verifies("capm_expected_return", "alpha", "fama_french_expected_excess", "annualize_sharpe", "sharpe_ratio",
          method="recovering known coefficients from constructed data")
def test_factor_identities():
    market = RNG.normal(0.01, 0.04, 500)
    asset = 0.002 + 1.3 * (market - 0.001) + 0.001
    close(rm.capm_expected_return(1.3, 0.001, market.mean()), (asset - 0.002).mean())
    close(rm.alpha(asset.mean(), 1.3, 0.001, market.mean()), 0.002)
    close(rm.fama_french_expected_excess(0.01, 1.1, 0.4, -0.2, 0.05, 0.02, 0.03), np.dot([1, 1.1, 0.4, -0.2], [0.01, 0.05, 0.02, 0.03]))
    close(rm.sharpe_ratio(X, 0.0001), stats.ttest_1samp(X - 0.0001, 0).statistic / math.sqrt(X.size))
    close(rm.annualize_sharpe(0.1, 252), (0.1 * 252) / math.sqrt(252))


@verifies("kelly_bet_fraction", "kelly_continuous", method="numerical maximisation of expected log growth")
def test_kelly():
    for p, b in ((0.55, 1.0), (0.3, 3.0)):
        g = lambda f: -(p * math.log1p(b * f) + (1 - p) * math.log1p(-f))  # noqa: E731
        best = optimize.minimize_scalar(g, bounds=(0, 0.999), method="bounded", options={"xatol": 1e-10}).x
        close(rm.kelly_bet_fraction(p, b), best, rel=1e-6)
    mu, rf, sigma = 0.08, 0.02, 0.2
    growth = lambda f: -(rf + f * (mu - rf) - 0.5 * f**2 * sigma**2)  # noqa: E731
    close(rm.kelly_continuous(mu, rf, sigma), optimize.minimize_scalar(growth).x, rel=1e-6)


@verifies("parametric_var", "parametric_es", "max_drawdown", method="normal quantile, tail integration and all-pairs search")
def test_tail_risk():
    q = optimize.brentq(lambda z: integrate.quad(stats.norm.pdf, -np.inf, z)[0] - 0.99, 0, 5)
    close(rm.parametric_var(0.02, 1e6, 0.99), q * 0.02e6, rel=1e-7)
    tail = integrate.quad(lambda z: z * stats.norm.pdf(z), q, np.inf)[0] / 0.01
    close(rm.parametric_es(0.02, 1e6, 0.99), tail * 0.02e6, rel=1e-7)
    eq = 100 * np.cumprod(1 + X)
    close(rm.max_drawdown(eq), max((eq[i] - eq[j]) / eq[i] for i in range(eq.size) for j in range(i, eq.size)))


@verifies("mid_price", "spread_bps", "half_spread_cost_bps", "book_imbalance", "weighted_mid", "vwap", "twap",
          "implementation_shortfall", method="share-by-share and cash-flow accounting")
def test_execution():
    bid, ask = 99.9, 100.2
    mid = sum((bid, ask)) / 2
    close(rm.mid_price(bid, ask), mid)
    close(rm.spread_bps(bid, ask), 1e4 * (ask - bid) / mid)
    close(rm.half_spread_cost_bps(bid, ask), 1e4 * (ask - mid) / mid)
    close(rm.book_imbalance(300, 100), np.mean([1] * 300 + [0] * 100))
    w = rm.weighted_mid(bid, ask, 300, 100)
    close(w, bid + (ask - bid) * rm.book_imbalance(300, 100))
    shares = [100.0] * 3 + [101.0] * 5
    close(rm.vwap([100, 101], [3, 5]), np.mean(shares))
    close(rm.twap([100, 101, 105]), 102)
    paid = 60 * 100.2 + 30 * 100.4
    real_pnl = 90 * 101.0 - paid
    paper_pnl = 100 * (101.0 - 100.0)
    close(rm.implementation_shortfall("buy", 100, [100.2, 100.4], [60, 30], 100, 101.0), paper_pnl - real_pnl)


@verifies("sqrt_impact", method="scaling-law properties")
def test_impact():
    base = rm.sqrt_impact(0.02, 10_000, 1e6)
    close(rm.sqrt_impact(0.02, 40_000, 1e6), 2 * base)
    close(rm.sqrt_impact(0.02, 1e6, 1e6, 0.5), 0.01)


@verifies("reservation_price", "optimal_spread", "as_quotes",
          method="indifference prices and numerically maximised quote utility for CARA preferences")
def test_avellaneda_stoikov():
    s, q, g, sig, tau, k = 100.0, 3.0, 0.1, 2.0, 0.5, 1.5
    nodes, weights = np.polynomial.hermite_e.hermegauss(120)

    def utility(cash, inventory):
        terminal = cash + inventory * (s + sig * math.sqrt(tau) * nodes)
        return float(weights @ -np.exp(-g * terminal) / math.sqrt(2 * math.pi))

    buy = optimize.brentq(lambda price: utility(-price, q + 1) - utility(0, q), 50, 150)
    sell = optimize.brentq(lambda price: utility(price, q - 1) - utility(0, q), 50, 150)
    r = rm.reservation_price(s, q, g, sig, tau)
    close(r, (buy + sell) / 2, rel=1e-9)
    # optimal distance premium when fill intensity is A exp(-k delta)
    premium = optimize.minimize_scalar(lambda d: -math.exp(-k * d) * (1 - math.exp(-g * d)),
                                       bounds=(1e-6, 10), method="bounded", options={"xatol": 1e-10}).x
    spread = rm.optimal_spread(g, sig, tau, k)
    close(spread, g * sig**2 * tau + 2 * premium, rel=1e-6)
    close(rm.as_quotes(s, q, g, sig, tau, k), [r - spread / 2, r + spread / 2])


@verifies("lag_signal", "strategy_returns", "survivorship_bias", method="explicit bar-by-bar ledger")
def test_backtest_mechanics():
    signal, rets = [1, -1, 0, 1, 1], [0.01, 0.02, -0.01, 0.03, -0.02]
    positions = [0, 0] + signal[:-2]
    close(rm.lag_signal(signal, 2), positions)
    held, ledger = 0, []
    for pos, ret in zip([0] + signal[:-1], rets):
        ledger.append(pos * ret - 0.001 * abs(pos - held))
        held = pos
    close(rm.strategy_returns(signal, rets, cost=0.001), ledger)
    close(rm.survivorship_bias([0.1, -0.4, 0.3], [True, False, True]), 0.2 - 0.0)


@verifies("walk_forward_splits", method="invariants: ordering, gap, coverage")
def test_walk_forward():
    for expanding in (False, True):
        splits = list(rm.walk_forward_splits(100, 40, 10, purge=3, expanding=expanding))
        assert len(splits) == 6
        for train, test in splits:
            assert test[0] - train[-1] == 4 and train[0] == (0 if expanding else test[0] - 40)
        assert np.concatenate([t for _, t in splits]).tolist() == list(range(40, 100))


@verifies("expected_max_sharpe", method="numerical integration of the maximum of N normals (approximation within 3%)")
def test_expected_max():
    for n in (10, 50, 1000):
        true = integrate.quad(lambda z: z * n * stats.norm.pdf(z) * stats.norm.cdf(z) ** (n - 1), -12, 12)[0]
        close(rm.expected_max_sharpe(n, 0.5), 0.5 * true, rel=0.03)


@verifies("probabilistic_sharpe_ratio", "deflated_sharpe_ratio", "min_track_record_length",
          method="simulation of the Sharpe estimator under normal returns")
def test_psr():
    true_sr, n = 0.15, 120
    data = RNG.normal(true_sr, 1.0, (100_000, n))
    est = data.mean(axis=1) / data.std(axis=1, ddof=1)
    # fraction of samples from a zero-skill world that fall below an observed Sharpe
    null = RNG.normal(0, 1.0, (100_000, n))
    null_sr = null.mean(axis=1) / null.std(axis=1, ddof=1)
    close(rm.probabilistic_sharpe_ratio(0.15, 0.0, n), np.mean(null_sr < 0.15), rel=0.01)
    bench = rm.expected_max_sharpe(20, 0.09)
    close(rm.deflated_sharpe_ratio(0.25, 20, 0.09, n), stats.norm.cdf((0.25 - bench) * math.sqrt(n - 1) / math.sqrt(1 + 0.5 * 0.25**2)))
    mtrl = rm.min_track_record_length(true_sr, 0.0)
    close(rm.probabilistic_sharpe_ratio(true_sr, 0.0, int(round(mtrl))), 0.95, rel=0.002)
    close(est.std(), math.sqrt((1 + 0.5 * true_sr**2) / (n - 1)), rel=0.02)


@verifies("precision", "recall", "f1_score", "classification_metrics", method="sklearn.metrics")
def test_classification():
    t, p = RNG.integers(0, 2, 500), RNG.integers(0, 2, 500)
    out = rm.classification_metrics(t, p)
    tn, fp, fn, tp = metrics.confusion_matrix(t, p).ravel()
    assert [out[k] for k in ("tp", "fp", "fn", "tn")] == [tp, fp, fn, tn]
    close(rm.precision(tp, fp), metrics.precision_score(t, p))
    close(rm.recall(tp, fn), metrics.recall_score(t, p))
    close(rm.f1_score(tp, fp, fn), metrics.f1_score(t, p))
    close(out["accuracy"], metrics.accuracy_score(t, p))


P2 = np.array([[0.95, 0.05], [0.10, 0.90]])


@verifies("stationary_distribution", "expected_duration", "hmm_filter",
          method="matrix powers and brute-force summation over all state paths")
def test_markov():
    close(rm.stationary_distribution(P2), np.linalg.matrix_power(P2, 2000)[0])
    close(rm.expected_duration(P2), [sum(k * p ** (k - 1) * (1 - p) for k in range(1, 3000)) for p in np.diag(P2)])
    obs, mu, sd = [0.01, -0.03, 0.002, 0.05], np.array([0.005, -0.01]), np.array([0.01, 0.03])
    pi = np.linalg.matrix_power(P2, 2000)[0]
    for t in range(len(obs)):
        mass = np.zeros(2)
        for path in itertools.product(range(2), repeat=t + 1):
            w = pi[path[0]] * np.prod([P2[a, b] for a, b in zip(path, path[1:])])
            mass[path[-1]] += w * np.prod(stats.norm.pdf(obs[: t + 1], mu[list(path)], sd[list(path)]))
        close(rm.hmm_filter(obs, P2, mu, sd)[t], mass / mass.sum())


@verifies("fit_gaussian_hmm", method="parameter recovery on data simulated from a known model")
def test_hmm_fit():
    states = [0]
    for _ in range(5999):
        states.append(int(RNG.random() < P2[states[-1], 1]))
    sd = np.array([0.01, 0.04])[states]
    data = np.array([0.001, -0.004])[states] + sd * RNG.standard_normal(6000)
    P, mu, sds, ll = rm.fit_gaussian_hmm(data, 2)
    order = np.argsort(sds)
    close(sds[order], [0.01, 0.04], rel=0.08)
    close(np.diag(P)[order], [0.95, 0.90], rel=0.04)
    assert math.isfinite(ll)


@verifies("check_strategy", method="recomputing each reported statistic with numpy and scipy")
def test_check_strategy():
    out = rm.check_strategy(X, periods_per_year=252)
    close(out["sharpe"], X.mean() / X.std(ddof=1) * math.sqrt(252))
    close(out["sharpe_t"], stats.ttest_1samp(X, 0).statistic)
    close(out["ann_vol"], X.std(ddof=1) * math.sqrt(252))
    close(out["skew"], stats.skew(X, bias=False))
    eq = np.concatenate([[1], np.cumprod(1 + X)])
    close(out["max_drawdown"], np.max(1 - eq / np.maximum.accumulate(eq)))
    close(out["var_historical"], -np.percentile(X, 5))


# ---------------------------------------------------------------- native implementations

@verifies("shannon_entropy", "kl_divergence", "js_divergence", "conditional_entropy", "mutual_information",
          method="scipy.stats.entropy, scipy jensenshannon and sklearn mutual_info_score")
def test_information():
    from scipy.spatial.distance import jensenshannon

    p, q = np.array([0.1, 0.2, 0.7, 0.0]), np.array([0.25, 0.25, 0.25, 0.25])
    close(rm.shannon_entropy(p), stats.entropy(p, base=2))
    close(rm.kl_divergence(p, q), stats.entropy(p, q, base=2))
    assert rm.kl_divergence(q, p) == math.inf
    close(rm.js_divergence(p, q), jensenshannon(p, q, base=2) ** 2)
    counts = np.array([[30, 10, 5], [5, 20, 30]])
    joint = counts / counts.sum()
    close(rm.mutual_information(joint, base=math.e), metrics.mutual_info_score(None, None, contingency=counts))
    close(rm.conditional_entropy(joint), stats.entropy(joint.ravel(), base=2) - stats.entropy(joint.sum(1), base=2))


@verifies("beta_binomial_posterior", method="numerical integration of likelihood times prior")
def test_beta_binomial():
    s, n, a, b = 7, 20, 2.0, 3.0
    kernel = lambda p: p ** (s + a - 1) * (1 - p) ** (n - s + b - 1)  # noqa: E731
    z = integrate.quad(kernel, 0, 1)[0]
    out = rm.beta_binomial_posterior(s, n, a, b, 0.9)
    close(out["mean"], integrate.quad(lambda p: p * kernel(p), 0, 1)[0] / z)
    close(integrate.quad(kernel, out["low"], out["high"])[0] / z, 0.9, rel=1e-7)


@verifies("newey_west_se", method="statsmodels OLS with HAC covariance")
def test_newey_west():
    for lags in (0, 5):
        ref = sm.OLS(Y, sm.add_constant(X)).fit(cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": False})
        out = rm.newey_west_se(X, Y, lags)
        close(out["coef"], ref.params)
        close(out["se"], ref.bse, rel=1e-8)


@verifies("ljung_box", method="statsmodels acorr_ljungbox")
def test_ljung_box():
    ref = acorr_ljungbox(Y, lags=[8])
    out = rm.ljung_box(Y, 8)
    close([out["stat"], out["p_value"]], [ref["lb_stat"].iloc[0], ref["lb_pvalue"].iloc[0]])


@verifies("variance_ratio", method="analytic value for AR(1) returns and null-rejection simulation")
def test_variance_ratio():
    phi, x = 0.3, np.zeros(400_000)
    e = RNG.standard_normal(x.size)
    for t in range(1, x.size):
        x[t] = phi * x[t - 1] + e[t]
    close(rm.variance_ratio(x, 2)["ratio"], 1 + phi, rel=0.01)
    rejections = [rm.variance_ratio(RNG.standard_normal(500), 4)["p_value"] < 0.05 for _ in range(2000)]
    assert 0.035 < np.mean(rejections) < 0.07


@verifies("binomial_option_price", method="hand-built tree, Black-Scholes limit and American bounds")
def test_binomial():
    u = math.exp(0.2)
    p = (math.exp(0.05) - 1 / u) / (u - 1 / u)
    close(rm.binomial_option_price(100, 100, 0.05, 0.2, 1, 1), math.exp(-0.05) * p * (100 * u - 100))
    for S, K, r, sigma, T, q in CASES:
        for kind in ("call", "put"):
            ref = _integral(S, K, r, sigma, T, q, kind)
            close(rm.binomial_option_price(S, K, r, sigma, T, 4000, kind, False, q), ref, rel=2e-3, abs_=2e-3)
    euro = rm.binomial_option_price(100, 110, 0.05, 0.3, 1, 1000, "put")
    amer = rm.binomial_option_price(100, 110, 0.05, 0.3, 1, 1000, "put", True)
    assert amer > euro and amer >= 10
    close(rm.binomial_option_price(100, 100, 0.05, 0.2, 1, 500, "call", True),
          rm.binomial_option_price(100, 100, 0.05, 0.2, 1, 500, "call"))


@verifies("monte_carlo_option_price", method="numerical integration, within four standard errors")
def test_monte_carlo():
    for S, K, r, sigma, T, q in CASES:
        for anti in (True, False):
            out = rm.monte_carlo_option_price(S, K, r, sigma, T, 400_000, 7, "put", anti, q)
            assert abs(out["price"] - _integral(S, K, r, sigma, T, q, "put")) < 4 * out["std_error"]


@verifies("risk_contributions", "risk_parity_weights", "effective_number_of_assets", "diversification_ratio",
          method="finite-difference gradient, scipy root finding and direct construction")
def test_portfolio_tools():
    vol = lambda w: math.sqrt(w @ S4 @ w)  # noqa: E731
    grad = optimize.approx_fprime(W, vol, 1e-7)
    close(rm.risk_contributions(W, S4), W * grad / vol(W), rel=1e-4)
    cov = S4 / S4.mean()
    sol = optimize.root(lambda x: x * (cov @ x) - 0.25, np.full(4, 0.5), tol=1e-13).x
    close(rm.risk_parity_weights(S4), sol / sol.sum(), rel=1e-7)
    close(rm.effective_number_of_assets([1, 1, 1, 0]), 3)
    series = R @ W
    close(rm.diversification_ratio(W, S4), W @ R.std(axis=0, ddof=1) / series.std(ddof=1))


@verifies("historical_var", "historical_expected_shortfall", method="quantile integration on a fine grid")
def test_historical_risk():
    r = np.sort(RNG.standard_t(4, 250) * 0.01)
    close(rm.historical_var(r, 0.95), -np.percentile(r, 5))
    levels = (np.arange(2_000_000) + 0.5) / 2_000_000 * 0.05
    close(rm.historical_expected_shortfall(r, 0.95), -r[(levels * r.size).astype(int)].mean(), rel=1e-4)


@verifies("kupiec_test", "christoffersen_test", method="log-likelihoods from scipy.stats and null simulation")
def test_var_backtests():
    out = rm.kupiec_test(12, 100, 0.95)
    close(out["stat"], 2 * (stats.binom.logpmf(12, 100, 0.12) - stats.binom.logpmf(12, 100, 0.05)))
    hits = RNG.random(400) < np.where(np.arange(400) % 40 < 8, 0.3, 0.02)
    a, b = hits[:-1], hits[1:]
    ll = lambda arr, p: stats.bernoulli.logpmf(arr.astype(int), p).sum()  # noqa: E731
    free = ll(b[~a], b[~a].mean()) + ll(b[a], b[a].mean())
    close(rm.christoffersen_test(hits.astype(int))["stat"], 2 * (free - ll(b, b.mean())))
    rejected = [rm.christoffersen_test((RNG.random(2000) < 0.1).astype(int))["p_value"] < 0.05 for _ in range(1000)]
    assert 0.02 < np.mean(rejected) < 0.09


@verifies("realized_volatility", "parkinson_volatility", "garman_klass_volatility", "rogers_satchell_volatility",
          method="recovery of a known volatility from finely simulated bars (discretisation bias within 3%)")
def test_range_volatility():
    sigma, days, steps = 0.2, 4000, 2000
    z = RNG.normal(0, sigma / math.sqrt(252 * steps), (days, steps))
    path = np.concatenate([np.zeros((days, 1)), np.cumsum(z, axis=1)], axis=1)
    o, h, lo, c = (np.exp(a) for a in (path[:, 0], path.max(1), path.min(1), path[:, -1]))
    close(rm.realized_volatility(path[:, -1]), sigma, rel=0.03)
    for value in (rm.parkinson_volatility(h, lo), rm.garman_klass_volatility(o, h, lo, c),
                  rm.rogers_satchell_volatility(o, h, lo, c)):
        close(value, sigma, rel=0.03)


@verifies("amihud_illiquidity", "roll_spread", method="direct average and simulation of the Roll model")
def test_liquidity():
    vol = RNG.uniform(1e6, 2e6, X.size)
    close(rm.amihud_illiquidity(X, vol), sum(abs(a) / b for a, b in zip(X, vol)) / X.size)
    mid = 100 + np.cumsum(RNG.normal(0, 0.02, 200_000))
    trade = mid + 0.05 * RNG.choice([-1, 1], mid.size)
    close(rm.roll_spread(trade), 0.1, rel=0.03)


@verifies("holm_adjust", "benjamini_hochberg", method="statsmodels multipletests")
def test_adjustments():
    p = np.concatenate([RNG.random(30), RNG.random(10) * 0.01])
    close(rm.holm_adjust(p), multipletests(p, method="holm")[1])
    close(rm.benjamini_hochberg(p), multipletests(p, method="fdr_bh")[1])


@verifies("purged_kfold_splits", "stationary_bootstrap_indices", method="invariants and block-length statistics")
def test_resampling():
    splits = rm.purged_kfold_splits(103, 5, purge=2, embargo=3)
    assert sorted(i for _, test in splits for i in test) == list(range(103))
    for train, test in splits:
        forbidden = set(range(test[0] - 2, test[-1] + 4))
        assert not forbidden & set(train) and set(train) == set(range(103)) - forbidden
    idx = np.array(rm.stationary_bootstrap_indices(100_000, 10, seed=3))
    breaks = np.mean(np.diff(idx) % 100_000 != 1)
    close(breaks, 0.1, rel=0.05)


@verifies("brier_score", "population_stability_index", method="sklearn brier_score_loss and histogram construction")
def test_diagnostics():
    p, y = RNG.random(300), RNG.integers(0, 2, 300)
    close(rm.brier_score(p, y), metrics.brier_score_loss(y, p))
    a, b = RNG.normal(0, 1, 5000), RNG.normal(0.3, 1, 5000)
    edges = np.quantile(a, np.linspace(0, 1, 11))
    edges[0], edges[-1] = -np.inf, np.inf
    pa, pb = np.histogram(a, edges)[0] / a.size, np.histogram(b, edges)[0] / b.size
    close(rm.population_stability_index(a, b), np.sum((pb - pa) * np.log(pb / pa)))


@verifies("point_in_time_split", method="scikit-learn TimeSeriesSplit on a regular clock with a gap")
def test_regular_clock():
    from sklearn.model_selection import TimeSeriesSplit
    d = np.arange(50)
    for train, test in TimeSeriesSplit(n_splits=4, test_size=6, gap=3).split(d):
        split = rm.point_in_time_split(d, d, d+1, test[0], test[-1]+1, 2)
        assert split["train"] == train.tolist()
        assert split["test"] == test.tolist()


@verifies("constrained_rebalance", method="analytical two-asset soft threshold with clipping")
def test_rebalance_reference():
    for difference in (-.1, -.03, -.005, 0., .025, .1):
        result = rm.constrained_rebalance([difference, 0], [[.1, 0], [0, .1]],
                                          [.5, .5], [.65, .9], [.01, .01], .25)
        tilt = np.sign(difference)*max(abs(difference)-.02, 0)/.2
        expected = np.clip(.5 + tilt, .25, .65)
        close(result["weights"], [expected, 1-expected], abs_=1e-7)
        close(result["cost"], .02*abs(expected-.5), abs_=1e-8)


@verifies("rank_ic", method="SciPy Spearman with statsmodels intercept-only HAC and delayed prices")
def test_rank_ic():
    rng = np.random.default_rng(119)
    s = rng.integers(0, 5, size=(50, 35))
    p = np.exp(rng.normal(size=(56, 35)))
    ic = [stats.spearmanr(s[t], p[t+6]/p[t+2]-1).statistic for t in range(50)]
    fit = sm.OLS(ic, np.ones(50)).fit(cov_type="HAC", cov_kwds={"maxlags":5, "use_correction":False})
    out = rm.rank_ic(s, p, 4, 5, 2)
    close(out["ic"], ic)
    close(out["mean_ic"], fit.params[0])
    close(out["hac_se"], fit.bse[0])
