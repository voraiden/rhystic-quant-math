"""European model comparisons and fixed-beta smile calibration."""
from __future__ import annotations
import math
import cmath
import numpy as np
from scipy.integrate import quad
from scipy.optimize import least_squares
from scipy.stats import poisson

from .futures import _number
from .forward_options import _inputs, _log_ratio, _premium


def merton_jump(kind: str, spot: float, strike: float, years: float, rate: float,
                volatility: float, intensity: float, jump_mean: float, jump_std: float,
                yield_rate: float=0., tolerance: float=1e-9) -> dict:
    """European Merton diffusion with independent Gaussian log jumps.

    Specify risk-neutral Poisson intensity per year and mean and standard
    deviation of log jump size. Bound omitted payoffs under both Poisson
    measures. Currency per unit. See Merton (1976).
    """
    _,k,t,_,v,_,d,f,sign=_inputs("bsm",kind,spot,strike,years,rate,volatility,yield_rate)
    lam,mu,sig,tol=map(_number,(intensity,jump_mean,jump_std,tolerance))
    if lam<0 or sig<0 or not 0<tol<1 or abs(mu)>1 or sig>1 or lam*t>50:
        raise ValueError("unsupported jump parameters or tolerance")
    shift=mu+.5*sig*sig
    mean=t*lam
    tilted=mean*math.exp(shift)
    correction=mean*math.expm1(shift)
    terms=[]
    for n in range(512):
        forward=_number(f*math.exp(n*shift-correction))
        total_vol=math.hypot(v,math.sqrt(n/t)*sig) if t else v
        w=math.exp(-mean+n*math.log(mean)-math.lgamma(n+1)) if mean else 1.
        terms.append(w*_premium("bsm",k,t,total_vol,d,forward,sign))
        bound=d*(f*poisson.sf(n,tilted)+k*poisson.sf(n,mean))
        if bound<=tol:break
    else:raise ArithmeticError("Poisson remainder too large")
    return dict(price=_number(math.fsum(terms)),method="merton_jump",terms=len(terms),
                truncation_bound=_number(bound),converged=True,asset_class="equity_etf_index",
                assumptions=["European","flat continuous rates and yield","independent risk-neutral lognormal jump factors"])


def heston(kind: str, spot: float, strike: float, years: float, rate: float,
           initial: float, long_run: float, speed: float, vol_of_vol: float,
           rho: float, yield_rate: float=0., tolerance: float=1e-7) -> dict:
    """European Heston price by damped Fourier inversion with a Gaussian control.

    initial and long_run are annual variances. speed is per year, rho is
    the spot-variance shock correlation. Currency per unit. See Heston
    (1993) and the branch-stability discussion in Cui et al. (2017).
    """
    _,k,t,_,_,_,d,f,sign=_inputs("bsm",kind,spot,strike,years,rate,0.,yield_rate)
    v0,theta,a,nu,r,tol=map(_number,(initial,long_run,speed,vol_of_vol,rho,tolerance))
    if (min(v0,theta,a)<=0 or nu<0 or abs(r)>=1 or not 1e-11<=tol<=.01
            or 0<nu<1e-5 or max(v0,theta)>4 or max(a,nu)>20 or t>30):
        raise ValueError("unsupported parameters or tolerance")
    variance=theta*t+(v0-theta)*(-math.expm1(-a*t)/a)
    base=_premium("bsm",k,t,math.sqrt(variance/t) if t else 0.,d,f,sign)
    result=dict(method="heston",asset_class="equity_etf_index",feller=2*a*theta>=nu**2,
                assumptions=["European","flat continuous rates and yield","risk-neutral square-root variance"])
    if not t or not nu:
        return dict(**result,price=_number(base),error_estimate=0.,converged=True,evaluations=0)
    m=_log_ratio(f,k)
    scale=_number(d*math.sqrt(f)*math.sqrt(k)/math.pi)
    if variance<=0 or scale==0:raise ValueError("unresolved scale")
    root=math.sqrt(variance)
    def integrand(w):
        u=w/root
        z=u*u+.25
        b=a-r*nu*(.5+1j*u)
        h=cmath.sqrt(b*b+nu*nu*z)
        c=-z/(b+h)
        # Rationalized Riccati solution. log1p preserves the small-nu limit.
        g=nu**2*c/(b+h)
        em=np.expm1(-h*t)
        D=-c*em/(1-g*(em+1))
        wlog=-g*em/(1-g)
        # Complex log(1+w) can lose its real part when |w| is tiny.
        if abs(wlog)<.25:
            x,y=wlog.real,wlog.imag
            logged=complex(.5*math.log1p(2*x+x*x+y*y),math.atan2(y,1+x))
        else:
            logged=cmath.log(1+wlog)
        C=a*theta*(c*t-2*logged/(nu*nu))
        diff=math.exp(-.5*variance*z)-cmath.exp(C+D*v0)
        return scale*(cmath.exp(1j*u*m)*diff).real/(z*root)
    data=quad(integrand,0,np.inf,epsabs=tol*.2,epsrel=0.,limit=350,full_output=1)
    if len(data)!=3:raise ArithmeticError("Heston quadrature unresolved")
    correction,error,info=data
    value=_number(base+correction)
    lo=d*max(sign*(f-k),0.)
    hi=d*(f if sign==1 else k)
    if not lo<=value<=hi or error>tol:
        raise ArithmeticError("unresolved price or quadrature error")
    return dict(**result,price=value,error_estimate=float(error),converged=True,evaluations=info["neval"])


def sabr_vol(forward: float, strike: float, years: float, alpha: float,
             beta: float, rho: float, nu: float) -> float:
    """Hagan et al. lognormal SABR expansion for a positive forward and strike.

    Returns annual fractional Black volatility. Correlation strictly inside
    (-1,1), beta in [0,1]. An asymptotic approximation without a tail guarantee.
    """
    f,k,t,a,b,r,n=map(_number,(forward,strike,years,alpha,beta,rho,nu))
    if min(f,k,t,a)<=0 or n<0 or not 0<=b<=1 or abs(r)>=1:raise ValueError("invalid SABR domain")
    m=_log_ratio(f,k)
    h=1-b
    s=a*math.exp(-.5*h*(math.log(f)+math.log(k)))
    u=(h*m)**2
    z=n*m/s
    if abs(z)<1e-5:
        ratio=1-.5*r*z+(2-3*r*r)*z*z/12
    else:
        # x(-z,r)=-x(z,-r). Use the positive side to avoid tail cancellation.
        p=abs(z)
        corr=r if z>0 else -r
        root=math.hypot(p-corr,math.sqrt((1-corr)*(1+corr)))
        arg=p*(1+(p-2*corr)/(root+1))/(1-corr)
        ratio=p/math.log1p(arg)
    correction=(h*s)**2/24+r*b*n*s/4+(2-3*r*r)*n*n/24
    v=_number(s*ratio*(1+t*correction)/(1+u/24+u*u/1920))
    if v<=0:raise ValueError("nonpositive SABR expansion")
    return v


def fit_sabr(forward: float, years: float, strikes: list[float], vols: list[float],
             beta: float, tolerance: float=.001) -> dict:
    """Fit one fixed-beta smile by bounded least squares in annual Black vols.

    Require five or more increasing strikes bracketing the forward. Return
    node residuals, condition estimate and discrete price-shape diagnostics.
    A fit is unusable if any convergence or stability gate fails.
    """
    f,t,b,tol=map(_number,(forward,years,beta,tolerance))
    k=list(map(_number,strikes))
    v=list(map(_number,vols))
    if (not 5<=len(k)==len(v)<=256 or k!=sorted(set(k)) or not k[0]<f<k[-1]
            or min(k+v+[t,tol])<=0 or not 0<=b<=1):
        raise ValueError("insufficient or invalid smile")
    def residual(params):
        a,r,n=params
        return np.array([sabr_vol(f,x,t,a*f**(1-b),b,r,n)-y for x,y in zip(k,v)])
    atm=min(2.,max(.001,float(np.interp(f,k,v))))
    sol=least_squares(residual,[atm,0.,.3],bounds=([1e-6,-.999,0.],[3.,.999,4.]),
                      max_nfev=400,ftol=1e-12,gtol=1e-12,xtol=1e-12)
    a,r,n=map(float,sol.x)
    # Relative perturbations in positive scale parameters expose a flat
    # volatility-of-volatility direction even when its absolute column is finite.
    cond=float(np.linalg.cond(sol.jac*np.array([a,1.,n])))
    fitted=np.array(v)+sol.fun
    calls=[_premium("black76",x,t,y,1.,f,1) for x,y in zip(k,fitted)]
    slopes=np.diff(calls)/np.diff(k)
    shape=bool(max(slopes)<=1e-10 and min(slopes)>=-1-1e-10 and min(np.diff(slopes))>=-1e-10)
    stable=bool(cond<1e8 and n>1e-5 and not np.any(sol.active_mask))
    return dict(alpha=a*f**(1-b),beta=b,rho=r,nu=n,forward=f,years=t,
                strikes=k,fitted=fitted.tolist(),residuals=sol.fun.tolist(),evaluations=int(sol.nfev),
                condition=cond if math.isfinite(cond) else None,stable=stable,node_shape_valid=shape,
                converged=bool(sol.success and max(abs(sol.fun))<=tol and stable and shape),
                assumptions=["fixed beta","unweighted Black volatility errors","no extrapolation or calendar inference"])


def fit_heston(spot: float, rate: float, years: list[float], strikes: list[float],
               calls: list[list[float]], *, yield_rate: float=0.,
               tolerance: float=.01, iterations: int=50) -> dict:
    """Bounded price-space calibration on a small liquid European call panel.

    Constant carry, fixed starting point. Not an extrapolator. Reject static
    vertical and butterfly violations. Returns price residuals, Jacobian
    condition in logarithmic scale parameters, and Feller diagnostics.
    See Cui, del Bano Rollin and Germano (2017) for calibration challenges.
    """
    s,r,q,tol=map(_number,(spot,rate,yield_rate,tolerance))
    t,k=list(map(_number,years)),list(map(_number,strikes))
    p=np.asarray(calls)
    if (not 3<=len(t)<=8 or not 4<=len(k)<=10 or s<=0 or min(k)<=0 or not .04<=min(t)<=max(t)<=5
        or not k[0]<s<k[-1] or t!=sorted(set(t)) or k!=sorted(set(k)) or not 1e-6<=tol
        or type(iterations)!=int or not 1<=iterations<=100 or p.shape!=(len(t),len(k))
        or p.dtype.kind not in "iuf" or not np.isfinite(p).all()):
        raise ValueError("insufficient or invalid Heston panel")
    p=p.astype(float)
    for i,h in enumerate(t):
        d=math.exp(-r*h)
        f=s*math.exp((r-q)*h)
        slope=np.diff(p[i])/np.diff(k)
        if (np.any(p[i]<=d*np.maximum(f-np.array(k),0)) or max(p[i])>=d*f or
            max(slope)>1e-10 or min(slope)<-d-1e-10 or min(np.diff(slope)) < -1e-10):
            raise ValueError("unusable call bounds, vertical or butterfly")
    if r==q and np.any(np.diff(p*np.exp(r*np.asarray(t))[:,None],axis=0)<-1e-10):
        raise ValueError("calendar violation")

    def residual(params):
        return np.array([heston("call",s,x,h,r,*params,q,tolerance=1e-8)["price"]-p[i,j]
                         for i,h in enumerate(t) for j,x in enumerate(k)])

    fit=least_squares(residual,[.04,.04,1.5,.35,-.4],x_scale="jac",
                      bounds=([.002,.002,.05,.01,-.95],[.6,.6,8.,1.5,.95]),
                      max_nfev=iterations,ftol=1e-10,gtol=1e-10,xtol=1e-10)
    v,theta,a,n,c=map(float,fit.x)
    cond=float(np.linalg.cond(fit.jac*np.array([v,theta,a,n,1.])))
    stable=bool(cond<1e7 and not np.any(fit.active_mask))
    return dict(initial=v,long_run=theta,speed=a,vol_of_vol=n,rho=c,
                years=t,strikes=k,feller=2*a*theta>=n*n,stable=stable,
                price_residuals=fit.fun.reshape(p.shape).tolist(),condition=cond if math.isfinite(cond) else None,
                converged=bool(fit.success and stable and max(abs(fit.fun))<=tol),evaluations=int(fit.nfev),
                assumptions=["flat continuous carry","unweighted call price errors","single start","no inferred wing data"])

