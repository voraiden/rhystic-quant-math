"""European forward options. All prices and derivatives per one underlying unit."""
from __future__ import annotations
import math
import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr, log_ndtr, erf
from .futures import _number


def _inputs(model,kind,underlying,strike,years,rate,volatility,yield_rate):
    x,k,t,r,v,q=map(_number,(underlying,strike,years,rate,volatility,yield_rate))
    if model not in ("bsm","black76","bachelier") or kind not in ("call","put"):
        raise ValueError("unsupported model or option kind")
    if t<0 or v<0 or (model!="bachelier" and min(x,k)<=0):
        raise ValueError("invalid years, volatility or lognormal price")
    if model!="bsm" and q:
        raise ValueError("do not apply a dividend yield to an existing forward")
    try:
        d=math.exp(-r*t)
        f=x*math.exp((r-q)*t) if model=="bsm" else x
    except OverflowError as exc:
        raise ValueError("invalid discount or forward scale") from exc
    if not math.isfinite(f) or d==0 or (model!="bachelier" and f<=0):
        raise ValueError("discount or forward outside numerical range")
    return x,k,t,r,v,q,d,f,1 if kind=="call" else -1


def _pdf(z):
    return math.exp(-.5*z*z)/math.sqrt(2*math.pi)


def _log_ratio(f,k):
    return math.log1p((f-k)/k) if abs(f-k)<.5*k else math.log(f)-math.log(k)


def _premium(model,k,t,v,d,f,sign):
    intrinsic=max(sign*(f-k),0.)
    s=_number(v*math.sqrt(t))
    if s==0:
        return d*intrinsic
    if model=="bachelier":
        a=abs(f-k)/s
        extrinsic=s*max(0.,_pdf(a)-a*float(ndtr(-a))) if a<39 else 0.
    elif f==k:
        extrinsic=f*erf(s/math.sqrt(8))
    else:
        # Payoff parity, evaluating the OTM leg without subtracting two large prices.
        lo,hi=min(f,k),max(f,k)
        h=_log_ratio(lo,hi)
        z=h/s+.5*s
        if z < -39:
            extrinsic=0.
        else:
            left=log_ndtr(z)
            diff=log_ndtr(z-s)-left-h
            extrinsic=lo*math.exp(left)*(-math.expm1(min(0.,diff)))
    return d*(intrinsic+extrinsic)


def price(model: str, kind: str, underlying: float, strike: float, years: float,
          rate: float, volatility: float, yield_rate: float=0.) -> dict:
    """Discounted European payoff, flat continuous rates. Black uses fractional
    volatility. Bachelier uses absolute quote units per square root year.
    At zero maturity or variance returns discounted intrinsic value.
    """
    x,k,t,r,v,q,d,f,sign=_inputs(model,kind,underlying,strike,years,rate,volatility,yield_rate)
    premium=_number(_premium(model,k,t,v,d,f,sign))
    return dict(model=model,price=premium,converged=True,method="analytic",
                asset_class="equity_etf_index" if model=="bsm" else "future",
                assumptions=["European","constant rates and volatility",
                             "continuous yield" if model=="bsm" else "fixed forward input",
                             "absolute volatility" if model=="bachelier" else "fractional volatility"])


def implied(model: str, kind: str, underlying: float, strike: float, years: float,
            rate: float, premium: float, yield_rate: float=0.) -> dict:
    """Bracket and invert the premium. Refuses impossible or unidentifiable quotes."""
    x,k,t,r,_,q,d,f,sign=_inputs(model,kind,underlying,strike,years,rate,0.,yield_rate)
    premium=_number(premium)
    lower=d*max(sign*(f-k),0.)
    if not t or premium<lower or (model!="bachelier" and premium>=d*(f if sign==1 else k)):
        raise ValueError("nonidentifiable expiry or premium outside bounds")
    if premium==lower:
        return dict(volatility=0.,residual=0.,iterations=0,converged=True,boundary=True)
    def error(v):
        return _premium(model,k,t,v,d,f,sign)-premium
    high=max(1.,abs(f-k),premium/d) if model=="bachelier" else .5
    for _ in range(64):
        if error(high)>=0:
            break
        high*=2
    else:
        raise ValueError("unable to bracket implied volatility")
    if error(high)==0:
        root,it=high,0
    else:
        root,info=brentq(error,0.,high,xtol=1e-15,rtol=1e-14,full_output=True,disp=False)
        if not info.converged:
            raise ValueError("implied volatility solver failed")
        it=info.iterations
    residual=error(root)
    if root<=0 or abs(residual)>max(16*math.ulp(premium),1e-9*(premium-lower)):
        raise ValueError("unreliable inversion at supplied quote precision")
    return dict(volatility=root,residual=residual,iterations=it,converged=True,boundary=False)


def greeks(model: str, kind: str, underlying: float, strike: float, years: float,
           rate: float, volatility: float, yield_rate: float=0.) -> dict[str,float]:
    """Unit sensitivities at fixed spot (BSM) or forward. Theta, charm, color and
    veta use elapsed years. Raw volatility and rate derivatives are per unit.
    """
    x,k,t,r,v,q,d,f,sign=_inputs(model,kind,underlying,strike,years,rate,volatility,yield_rate)
    if not v or not t:
        raise ValueError("positive time and volatility required for smooth Greeks")
    value=_premium(model,k,t,v,d,f,sign)
    s=v*math.sqrt(t)
    if not 0<s<math.inf:
        raise ValueError("unrepresentable total deviation")
    forward=model!="bsm"
    carry=0. if forward else r-q
    decay=r if forward else q
    discount=d if forward else math.exp(-q*t)
    normal=model=="bachelier"
    if normal:
        z=(f-k)/s
        dz_dt=-z/(2*t)
        dz_dv=-z/v
        scale=1.
    else:
        z=_log_ratio(f,k)/s+s/2
        dz_dt=(carry+.5*v*v)/s-z/(2*t)
        dz_dv=(s-z)/v
        scale=x
    if not math.isfinite(z) or not scale*s:
        raise ValueError("unrepresentable derivative scale")
    density=discount*_pdf(z)
    delta=sign*discount*ndtr(sign*z)
    gamma=density/(scale*s)
    vega=density*scale*math.sqrt(t)
    theta=r*value-carry*x*delta-.5*v*v*scale*scale*gamma
    rho=-t*value if forward else t*(x*delta-value)
    values=dict(delta=delta,gamma=gamma,vega=vega,theta=theta,rho=rho,
                vanna=density*dz_dv,volga=-vega*z*dz_dv,
                charm=decay*delta-density*dz_dt,
                speed=-gamma*(z/s+(0 if normal else 1))/scale,
                color=gamma*(decay+z*dz_dt+.5/t),
                zomma=gamma*(-z*dz_dv-1/v),
                veta=vega*(decay+z*dz_dt-.5/t))
    return {key:_number(val,key) for key,val in values.items()}


def surface(strikes: list[float], years: list[float], premiums: list[list[float]],
            forwards: list[float], rate: float) -> dict:
    """Black call grid with discrete arbitrage checks. Common positive strikes,
    constant forward across expiries. Never extrapolate or silently repair.
    """
    k,t,f,p=[np.asarray(a,dtype=float) for a in (strikes,years,forwards,premiums)]
    r=_number(rate)
    if (k.ndim!=1 or t.ndim!=1 or len(k)<3 or len(t)<2 or f.shape!=t.shape
            or p.shape!=(len(t),len(k)) or not all(np.isfinite(a).all() for a in (k,t,f,p))
            or min(k)<=0 or min(t)<=0 or min(f)<=0 or min(np.diff(k))<=0 or min(np.diff(t))<=0):
        raise ValueError("insufficient or invalid surface grid")
    if np.any(f!=f[0]):
        raise ValueError("align common forward moneyness before calendar comparison")
    vols=[]
    for row,tenor,forward in zip(p,t,f):
        slope=np.diff(row)/np.diff(k)
        if (max(slope)>1e-10 or min(slope)<-math.exp(-r*tenor)-1e-10 or min(np.diff(slope)) < -1e-10):
            raise ValueError("vertical spread or butterfly arbitrage")
        fit=[implied("black76","call",forward,x,tenor,r,y) for x,y in zip(k,row)]
        if any(z["boundary"] for z in fit):
            raise ValueError("boundary quote provides insufficient volatility information")
        vols.append([z["volatility"] for z in fit])
    if np.min(np.diff(np.square(vols)*t[:,None],axis=0)) < -1e-10:
        raise ValueError("calendar arbitrage")
    return dict(axes=["expiry","strike"],years=t.tolist(),strikes=k.tolist(),volatility=vols,
                valid=True,diagnostics=["nodes only","flat forward","no extrapolation"],
                uncertainty="no bid-ask intervals supplied")
