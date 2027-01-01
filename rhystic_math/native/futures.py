"""Linear futures reference mathematics v1. No execution or ledger access."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
import math
from typing import Sequence

import numpy as np


def _number(x, name="value"):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,float,np.integer,np.floating)):
        raise ValueError(f"expected numeric {name}")
    if not math.isfinite(x):
        raise ValueError(f"nonfinite {name}")
    return float(x)


def _amount(x):
    try:
        d = Decimal(str(x))
    except InvalidOperation as exc:
        raise ValueError("invalid decimal amount") from exc
    if not d.is_finite() or len(d.as_tuple().digits)>24 or not -16<=d.adjusted()<=16:
        raise ValueError("amount outside supported precision")
    return d


def tick_value(tick: str, multiplier: str) -> str:
    """Currency per tick for a positive decimal tick and multiplier. Exact decimal string."""
    t,m = map(_amount,(tick,multiplier))
    if min(t,m)<=0:
        raise ValueError("positive tick and multiplier required")
    with localcontext() as ctx:
        ctx.prec=64
        return str(t*m)


def settlement(previous: str, current: str, contracts: int, multiplier: str,
               tick: str, places: int=2) -> dict:
    """Signed whole contracts held through two settlements, including negative prices.

    Standard per-contract monetary rounding, ties away from zero. Prices must be
    on tick. No trade cash flows, fees, currency conversion or special rounding.
    """
    if type(contracts) is not int or abs(contracts)>10**9 or type(places) is not int or not 0<=places<=8:
        raise ValueError("invalid contract count or monetary precision")
    a,b,m,t=map(_amount,(previous,current,multiplier,tick))
    unit=Decimal(1).scaleb(-places)
    with localcontext() as ctx:
        ctx.prec=80
        value=tick_value(t,m)
        if a%t or b%t:
            raise ValueError("off-tick price")
        def mark(price):
            return (price*m).quantize(unit,rounding=ROUND_HALF_UP)
        change=(mark(b)-mark(a))*contracts
        return dict(tick_value=value, ticks=int((b-a)/t), variation_margin=str(change),
                    signed_notional=str(b*m*contracts), gross_notional=str(abs(b*m*contracts)))


def carry_curve(spot: float, years: Sequence[float], quotes: Sequence[float],
                financing: float, income: float=0., storage: float=0.,
                convenience: float=0.) -> list[dict]:
    """Positive spot, ACT/365 year fractions and continuous annual rates.

    F=S exp((financing+storage-income-convenience)T). Quoted basis F-S can
    be negative. Nonpositive futures have no log-implied financing rate.
    """
    s,r,q,u,c=map(_number,(spot,financing,income,storage,convenience))
    if s<=0 or len(years)!=len(quotes) or len(years)==0:
        raise ValueError("positive spot and matching nonempty vectors required")
    out=[]
    last_time,last_price=0.,s
    for maturity,quote in zip(years,quotes):
        t,f=_number(maturity),_number(quote)
        if t<=last_time:
            raise ValueError("positive increasing maturities required")
        try:
            fair=s*math.exp((r+u-q-c)*t)
        except OverflowError as exc:
            raise ValueError("carry overflow") from exc
        if fair<=0:
            raise ValueError("carry underflow")
        implied=(math.log(f)-math.log(s))/t-u+q+c if f>0 else None
        spread=f-last_price
        row=dict(years=t,quote=f,basis=f-s,fair=fair,mispricing=f-fair,
                 implied_financing=implied,spread=spread,slope=spread/(t-last_time),
                 regime="contango" if spread>0 else "backwardation" if spread<0 else "flat")
        for x in row.values():
            if isinstance(x,float):
                _number(x)
        out.append(row)
        last_time,last_price=t,f
    return out


def continuous(times: Sequence[int], symbols: Sequence[str], prices: Sequence[Sequence[float]],
               roll_by: Sequence[int], *, rule: str="calendar", adjustment: str="difference",
               activity=None, known_at=None, multiplier: float=1., capital: float=1.) -> list[dict]:
    """Forward-linked settlements, preserving executable identities and economic P&L.

    UTC integer ticks in increasing order. One mandatory switch deadline per
    adjacent pair, on the supplied grid. Volume or open interest can accelerate
    a roll only using a previous row published strictly before execution. Close
    the old and open the new at the same timestamp. Full rectangular panel.
    Returns are changes times multiplier over fixed positive capital. No costs.
    """
    m,base=map(_number,(multiplier,capital))
    if min(m,base)<=0 or rule not in ("calendar","volume","open_interest") or adjustment not in ("unadjusted","difference","ratio"):
        raise ValueError("invalid roll convention, multiplier or capital")
    times,symbols,deadlines=list(times),list(symbols),list(roll_by)
    if not times or not symbols or any(not isinstance(s,str) or not s for s in symbols) or len(set(symbols))!=len(symbols):
        raise ValueError("unique contract identifiers required")
    if any(type(t) is not int for t in times+deadlines) or times!=sorted(set(times)):
        raise ValueError("ordered unique integer times required")
    if len(deadlines)!=len(symbols)-1 or deadlines!=sorted(set(deadlines)) or not set(deadlines)<=set(times[1:]):
        raise ValueError("one ordered executable deadline per transition required")
    def panel(values):
        a=np.asarray(values)
        if a.shape!=(len(times),len(symbols)) or a.dtype.kind not in "iuf" or not np.isfinite(a).all():
            raise ValueError("complete finite time x contract panel required")
        return a
    p=panel(prices).astype(float)
    if adjustment=="ratio" and np.any(p<=0):
        raise ValueError("ratio adjustment requires positive prices")
    if rule!="calendar":
        v,known=panel(activity),panel(known_at)
        if known.dtype.kind not in "iu" or np.any(known<np.array(times)[:,None]) or np.any(v<0):
            raise ValueError("invalid publication times or activity")
    active=0
    add,scale=0.,1.
    result=[]
    for i,t in enumerate(times):
        old=active
        trigger=None
        signal_time=None
        if active<len(deadlines):
            if t>=deadlines[active]:
                trigger="calendar"
            elif rule!="calendar" and i:
                # The newest fully published comparison wins, never today's final volume.
                for j in range(i-1,-1,-1):
                    if max(known[j,active],known[j,active+1])<t:
                        if v[j,active+1]>v[j,active]:
                            trigger=rule
                            signal_time=times[j]
                        break
        pnl=(float(p[i,old])-float(p[i-1,old]))*m if i else 0.
        if trigger:
            active+=1
            if adjustment=="difference":
                add+=float(p[i,old])-float(p[i,active])
            elif adjustment=="ratio":
                scale*=float(p[i,old])/float(p[i,active])
                if scale<=0:
                    raise ValueError("ratio adjustment underflow")
        actual=float(p[i,active])
        result.append(dict(time=t,contract=symbols[active],pnl_contract=symbols[old],
                           settlement=actual,exit_price=float(p[i,old]) if trigger else None,
                           adjusted=_number(actual*scale+add),trigger=trigger,signal_time=signal_time,
                           pnl=_number(pnl),capital_return=_number(pnl/base)))
    return result
