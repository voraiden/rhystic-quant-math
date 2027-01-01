"""Static SSVI with an increasing ATM variance clock and Dupire diagnostics."""
from bisect import bisect_right
import math
import numpy as np
from scipy.optimize import least_squares
from .futures import _number
from .forward_options import _premium


def _curve(years,theta):
    t,w=list(map(_number,years)),list(map(_number,theta))
    if not (2<=len(t)==len(w) and t==sorted(set(t)) and w==sorted(set(w))
            and t[0]>0 and 1e-10<=w[0] and w[-1]<=25):
        raise ValueError("increasing positive times and ATM total variance required")
    return t,w


def _node(k,time,atm,slope,eta,rho):
    phi=eta/math.sqrt(atm*(1+atm))
    x=phi*k
    z=math.hypot(x+rho,math.sqrt(1-rho*rho))
    level=.5*(1+rho*x+z)
    w=atm*level
    first=.5*(rho+(x+rho)/z)
    wk=atm*phi*first
    wkk=.5*atm*phi*phi*(1-rho*rho)/z**3
    wt=slope*(level-first*x*(.5+.5*atm/(1+atm)))
    g=(1-k*wk/(2*w))**2-.25*wk*wk*(1/w+.25)+.5*wkk
    if min(w,wt,g)<=1e-14:
        raise ArithmeticError("unresolved SSVI density or calendar slope")
    return tuple(_number(v) for v in (w,math.sqrt(w/time),g,math.sqrt(wt/g)))


def ssvi_grid(years: list[float], theta: list[float], eta: float, rho: float,
              log_moneyness: list[float], times: list[float]) -> dict:
    """SSVI grid in log(K/F), including local volatility from the Dupire ratio.

    Strictly increasing ATM total variance knots. Linear interpolation, right
    derivative at interior knots and left at last. No time extrapolation.
    Shape phi(theta)=eta/sqrt(theta*(1+theta)). See Gatheral and Jacquier
    (2014), Corollary 4.1. Local volatility presumes deterministic carry.
    """
    t,w=_curve(years,theta)
    e,r=map(_number,(eta,rho))
    if not (0<=e and abs(r)<.999 and e**2*(1+abs(r))<=4):
        raise ValueError("unsafe SSVI shape")
    k,u=list(map(_number,log_moneyness)),list(map(_number,times))
    if (not k or not u or k!=sorted(set(k)) or u!=sorted(set(u)) or u[0]<t[0] or u[-1]>t[-1]
            or max(map(abs,k))>5 or len(k)*len(u)>100000):
        raise ValueError("invalid grid or extrapolation")
    rows=[]
    for time in u:
        i=min(len(t)-2,bisect_right(t,time)-1)
        slope=(w[i+1]-w[i])/(t[i+1]-t[i])
        atm=w[i]+slope*(time-t[i])
        rows.append([_node(x,time,atm,slope,e,r) for x in k])
    out=dict(axes=["years","log_moneyness"],years=u,log_moneyness=k,valid=True,
             assumptions=["deterministic carry","proportional dividends","piecewise linear ATM total variance",
                          "one-sided local vol at knots","model wings, no empirical tail guarantee"])
    for i,key in enumerate(("total_variance","volatility","density_factor","local_volatility")):
        out[key]=[[a[i] for a in row] for row in rows]
    return out


def fit_ssvi(years: list[float], log_moneyness: list[float],
             vols: list[list[float]], tolerance: float=.002) -> dict:
    """Joint smile fit in Black units using observed ATM variance as an anchor.

    Require an exact ATM column and two wings. Reject node arbitrage before
    fitting. Conservative eta cap sqrt(2) for every correlation.
    """
    t=list(map(_number,years))
    k=list(map(_number,log_moneyness))
    tol=_number(tolerance)
    p=np.asarray(vols)
    if (p.shape!=(len(t),len(k)) or p.dtype.kind not in "iuf" or not np.isfinite(p).all()
        or not 2<=len(t)<=60 or not 5<=len(k)<=150 or tol<=0 or min(t)<=0 or np.min(p)<=0
        or max(map(abs,k))>5 or k!=sorted(set(k)) or 0. not in k[2:-2]):
        raise ValueError("need positive finite quotes, ATM and two strikes per wing")
    total=p.astype(float)**2*np.array(t)[:,None]
    _,w=_curve(t,total[:,k.index(0)].tolist())
    if np.min(np.diff(total,axis=0)) < -1e-10:raise ValueError("calendar inversion")
    strikes=np.exp(k)
    for h,row in zip(t,p):
        calls=[_premium("black76",x,h,y,1.,1.,1) for x,y in zip(strikes,row)]
        slopes=np.diff(calls)/np.diff(strikes)
        if max(slopes)>1e-10 or min(slopes)<-1-1e-10 or min(np.diff(slopes)) < -1e-10:
            raise ValueError("spread or butterfly violation")
    def residual(x):
        m=np.asarray(w)[:,None]
        z=x[0]*np.asarray(k)/np.sqrt(m*(1+m))
        value=.5*m*(1+x[1]*z+np.sqrt((z+x[1])**2+1-x[1]**2))
        return (np.sqrt(value/np.array(t)[:,None])-p).ravel()
    fit=least_squares(residual,[.5,0],bounds=([0.,-.998],[math.sqrt(2),.998]),max_nfev=300,
                      xtol=1e-12,ftol=1e-12,gtol=1e-12)
    e,r=map(float,fit.x)
    cond=float(np.linalg.cond(fit.jac*np.array([e,1.])))
    stable=bool(cond<1e8 and not np.any(fit.active_mask) and np.ptp(total/np.asarray(w)[:,None])>1e-9)
    return dict(eta=e,rho=r,years=t,theta=w,residuals=fit.fun.reshape(p.shape).tolist(),
                stable=stable,condition=cond if math.isfinite(cond) else None,
                converged=bool(fit.success and stable and max(abs(fit.fun))<=tol),
                evaluations=int(fit.nfev),assumptions=["fixed ATM nodes","common forward moneyness grid","unweighted residuals"])
