"""Check Black-Scholes prices against numerical integration of the lognormal payoff.

The reference does not use d1, d2 or the normal CDF, so it is independent of the
closed form under test. Run: python benchmarks/verify_black_scholes.py
"""

import math

from scipy.integrate import quad

import rhystic_math as rm


def reference(s, k, r, sigma, t, call):
    drift, vol = (r - 0.5 * sigma**2) * t, sigma * math.sqrt(t)
    kink = (math.log(k / s) - drift) / vol

    def integrand(z):
        terminal = s * math.exp(drift + vol * z)
        payoff = terminal - k if call else k - terminal
        return payoff * math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)

    low, high = (kink, 12.0) if call else (-12.0, kink)
    if low >= high:
        return 0.0
    return math.exp(-r * t) * quad(integrand, low, high, epsabs=1e-12, epsrel=1e-12, limit=200)[0]


def grid():
    for k in (50, 80, 100, 120, 200):
        for r in (-0.01, 0.0, 0.05):
            for sigma in (0.05, 0.2, 0.8):
                for t in (0.02, 0.5, 1.0, 5.0):
                    yield 100.0, float(k), r, sigma, t


def run():
    worst, count = 0.0, 0
    for s, k, r, sigma, t in grid():
        for call, fn in ((True, rm.black_scholes_call), (False, rm.black_scholes_put)):
            worst = max(worst, abs(fn(S=s, K=k, r=r, sigma=sigma, T=t) - reference(s, k, r, sigma, t, call)))
            count += 1
    return count, worst


if __name__ == "__main__":
    n, worst_error = run()
    print(f"{n} prices, largest absolute difference {worst_error:.2e}")
