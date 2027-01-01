"""Reference scenarios for linear contracts and European option portfolios."""
from __future__ import annotations
import math
from fractions import Fraction
from .forward_options import greeks, price
from .futures import _number


def futures_risk(settles: list[float], shocks: list[float], counts: list[int],
                 multipliers: list[float], margins: list[float], equity: float) -> dict:
    """Parallel scenario in absolute price units. Margin per contract, no offsets."""
    if not counts or any(type(n) is not int for n in counts):
        raise ValueError("nonempty integer contract counts required")
    pnl,notional,margin=[],[],[]
    for s,h,n,m,g in zip(settles,shocks,counts,multipliers,margins,strict=True):
        s,h,m,g=map(_number,(s,h,m,g))
        if m<=0 or g<0:
            raise ValueError("positive multiplier and nonnegative margin required")
        pnl.append(_number(n*m*h))
        notional.append(_number(n*m*s))
        margin.append(_number(abs(n)*g))
    capital=_number(equity)
    if capital<=0:
        raise ValueError("positive equity required")
    total=math.fsum(pnl)
    requirement=math.fsum(margin)
    return dict(signed=notional,gross=math.fsum(map(abs,notional)),pnl=total,
                equity_return=_number(total/capital),margin=requirement,
                excess_after_shock=_number(capital+total-requirement))


def target_contracts(capital: float, annual_target: float, point_vol: float,
                     multiplier: float, margin: float, margin_budget: float) -> int:
    """Unsigned whole contracts, floor of risk and margin limits. Annual point volatility."""
    c,t,v,m,g,b=map(_number,(capital,annual_target,point_vol,multiplier,margin,margin_budget))
    if min(c,v,m,g)<=0 or min(t,b)<0 or b>c:
        raise ValueError("invalid risk or collateral budget")
    c,t,v,m,g,b=(Fraction(str(z)) for z in (c,t,v,m,g,b))
    return min((c*t)//(v*m),b//g)


def _check_legs(legs):
    if not legs or len(legs)>100:
        raise ValueError("one to 100 legs")
    for leg in legs:
        if not leg.get("instrument") or leg.get("style")!="european":
            raise ValueError("explicit European instrument required")
        if leg["kind"] not in ("call","put") or type(leg["quantity"]) is not int:
            raise ValueError("invalid option or quantity")
        if _number(leg["multiplier"])<=0 or _number(leg["premium"])<0:
            raise ValueError("invalid multiplier or premium")
        _number(leg["strike"])


def payoff(legs: list[dict], spots: list[float], *, shares: float=0.,
           basis: float=0., costs: float=0.) -> dict:
    """Single-expiry European cash settlement on a nonnegative underlying.
    All legs must identify the same instrument and expiry. Positive quantities
    are long. Entry premiums per unit and costs in total currency. Excludes
    financing, dividends, assignment and execution risk. Flat zero segments
    are reported separately. Null bounds indicate unbounded tails.
    """
    _check_legs(legs)
    shares,basis,costs=map(_number,(shares,basis,costs))
    if not spots or min(costs,basis)<0 or any(_number(x)<0 for x in spots):
        raise ValueError("nonnegative basis, costs and scenario prices required")
    if any(not l.get("expiry") or not l.get("instrument") or l.get("style")!="european"
           or l["strike"]<0 for l in legs) or len({(l["expiry"],l["instrument"]) for l in legs})!=1:
        raise ValueError("common European instrument and expiry required")
    def value(x):
        cash=[shares*(x-basis),-costs]
        for l in legs:
            intrinsic=max(0.,(1 if l["kind"]=="call" else -1)*(x-l["strike"]))
            cash.append(l["quantity"]*l["multiplier"]*(intrinsic-l["premium"]))
        return _number(math.fsum(cash))
    knots=sorted({0.,*(l["strike"] for l in legs)})
    vals=list(map(value,knots))
    tail=shares+math.fsum(l["multiplier"]*l["quantity"] for l in legs if l["kind"]=="call")
    roots={x for x,v in zip(knots,vals) if v==0}
    flat=[]
    for a,b,u,v in zip(knots,knots[1:],vals,vals[1:]):
        if u==v==0:
            flat.append([a,b])
        elif u<0<v or v<0<u:
            roots.add(a-u*(b-a)/(v-u))
    if not tail and vals[-1]==0:
        flat.append([knots[-1],None])
    if tail and vals[-1]/tail<0:
        roots.add(knots[-1]-vals[-1]/tail)
    return dict(spots=spots,pnl=list(map(value,spots)),breakevens=sorted(roots),zero_segments=flat,
                lower_pnl=None if tail<0 else min(vals),upper_pnl=None if tail>0 else max(vals),
                assumptions=["common European cash expiry","nonnegative prices","no financing or assignment"])


def reprice(legs: list[dict], model: str, underlying: float, rate: float,
            scenarios: list[dict], yield_rate: float=0., costs: float=0.) -> dict:
    """Same underlying, possibly different expiries. Absolute parallel shifts to
    underlying, annual rate and volatility. No scenario may pass first expiry.
    Net P&L is relative to signed entry premiums. All sensitivities per raw unit.
    """
    _check_legs(legs)
    if not scenarios or len(scenarios)>10000 or _number(costs)<0:
        raise ValueError("invalid scenarios or costs")
    if len({l["instrument"] for l in legs})!=1:
        raise ValueError("cannot sum sensitivities of distinct underlyings")
    if model!="bsm" and len({l["years"] for l in legs})!=1:
        raise ValueError("multiple forward expiries need separate forward quotes")
    exposure={}
    values=[]
    for leg in legs:
        n=leg["quantity"]*leg["multiplier"]
        unit=greeks(model,leg["kind"],underlying,leg["strike"],leg["years"],rate,leg["volatility"],yield_rate)
        for k,v in unit.items():
            exposure.setdefault(k,[]).append(n*v)
    for scenario in scenarios:
        dx,dr,dv,elapsed=(_number(scenario[k]) for k in ("price_shift","rate_shift","vol_shift","elapsed"))
        if elapsed<0:
            raise ValueError("negative elapsed time")
        cash=[-costs]
        for l in legs:
            result=price(model,l["kind"],underlying+dx,l["strike"],l["years"]-elapsed,
                         rate+dr,l["volatility"]+dv,yield_rate)
            cash.append(l["quantity"]*l["multiplier"]*(result["price"]-l["premium"]))
        values.append(_number(math.fsum(cash)))
    total={k:_number(math.fsum(v)) for k,v in exposure.items()}
    return dict(converged=True,instrument_class="European "+model,greeks=total,theta_day=total["theta"]/365,vega_point=total["vega"]/(1 if model=="bachelier" else 100),
                rho_point=total["rho"]/100,scenarios=scenarios,pnl=values,model=model,
                assumptions=["European","fixed absolute shocks","no funding or exercise before expiry"])
