"""Volatility from returns and from open-high-low-close bars, and liquidity proxies.

Range estimators assume continuous trading within a driftless (or, for
Rogers-Satchell, arbitrary-drift) log price and no overnight gap. Discrete
sampling makes the observed range too small, biasing them downward.
"""

from __future__ import annotations

import math

import numpy as np

from . import _validate as v


def _bars(**series) -> list:
    arrays = [v.vector(value, name) for name, value in series.items()]
    if len({a.size for a in arrays}) != 1:
        raise ValueError("price series must have equal length")
    if any(np.any(a <= 0) for a in arrays):
        raise ValueError("prices must be positive")
    named = dict(zip(series, arrays))
    high, low = named["high"], named["low"]
    if np.any(high < low) or any(np.any(named[k] > high) or np.any(named[k] < low)
                                 for k in named if k in ("open_", "close")):
        raise ValueError("bars are inconsistent: need low <= open, close <= high")
    return arrays


def _annual(variance: float, periods_per_year: float) -> float:
    return float(math.sqrt(max(variance, 0.0) * v.positive(periods_per_year, "periods_per_year")))


def realized_volatility(returns, periods_per_year: float = 252) -> float:
    """sqrt(mean(r^2) * periods_per_year): zero-mean realized volatility.

    >>> round(realized_volatility([0.01, -0.01], 252), 4)
    0.1587
    """
    r = v.vector(returns, "returns")
    return _annual(float(np.mean(r * r)), periods_per_year)


def parkinson_volatility(high, low, periods_per_year: float = 252) -> float:
    """Parkinson (1980): sigma^2 = mean(ln(H/L)^2) / (4 ln 2).

    >>> round(parkinson_volatility([101], [99], 252), 4)
    0.1907
    """
    h, low_ = _bars(high=high, low=low)
    return _annual(float(np.mean(np.log(h / low_) ** 2)) / (4.0 * math.log(2.0)), periods_per_year)


def garman_klass_volatility(open_, high, low, close, periods_per_year: float = 252) -> float:
    """Garman-Klass (1980): 0.5 ln(H/L)^2 - (2 ln 2 - 1) ln(C/O)^2, averaged over bars.

    >>> round(garman_klass_volatility([100], [101], [99], [100], 252), 4)
    0.2245
    """
    o, h, low_, c = _bars(open_=open_, high=high, low=low, close=close)
    var = 0.5 * np.log(h / low_) ** 2 - (2 * math.log(2.0) - 1.0) * np.log(c / o) ** 2
    return _annual(float(var.mean()), periods_per_year)


def rogers_satchell_volatility(open_, high, low, close, periods_per_year: float = 252) -> float:
    """Rogers-Satchell (1991): ln(H/C) ln(H/O) + ln(L/C) ln(L/O). Unaffected by drift.

    >>> rogers_satchell_volatility([100], [110], [100], [110], 252)
    0.0
    """
    o, h, low_, c = _bars(open_=open_, high=high, low=low, close=close)
    var = np.log(h / c) * np.log(h / o) + np.log(low_ / c) * np.log(low_ / o)
    return _annual(float(var.mean()), periods_per_year)


def amihud_illiquidity(returns, dollar_volume) -> float:
    """Amihud (2002): mean |return| / traded value. Units: 1 / currency; higher is less liquid.

    >>> round(amihud_illiquidity([0.01, -0.02], [1e6, 1e6]) * 1e8, 4)
    1.5
    """
    r, d = v.vector(returns, "returns"), v.vector(dollar_volume, "dollar_volume")
    if r.size != d.size or np.any(d <= 0):
        raise ValueError("dollar_volume must be positive and match returns")
    return float(np.mean(np.abs(r) / d))


def roll_spread(prices) -> float:
    """Roll (1984) effective spread: 2 sqrt(-Cov(dp_t, dp_{t-1})), in price units.

    Raises when the covariance is positive, where the model has no real solution.

    >>> round(roll_spread([100, 101, 100, 101, 100, 101]), 4)
    2.0
    """
    p = v.vector(prices, "prices", 4)
    d = np.diff(p)
    cov = float(np.cov(d[1:], d[:-1], ddof=1)[0, 1]) * (d.size - 2) / (d.size - 1)
    if cov > 0:
        raise ValueError("price changes are positively autocorrelated: Roll's estimator is undefined")
    return 2.0 * math.sqrt(-cov)
