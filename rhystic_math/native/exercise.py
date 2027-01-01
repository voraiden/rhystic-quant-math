"""Independent numerical option engines for flat-rate geometric diffusion."""
from __future__ import annotations

import math
import numpy as np
from scipy.linalg import solve_banded

from .futures import _number


def _parameters(kind, spot, strike, years, rate, volatility, yield_rate):
    s,k,t,r,v,q=map(_number,(spot,strike,years,rate,volatility,yield_rate))
    if kind not in ("call","put") or min(s,k,t,v)<=0 or max(s,k)>1e12:
        raise ValueError("positive spot, strike, years and volatility required")
    if max(abs(r*t),abs(q*t))>5 or not 1e-7<=v*math.sqrt(t)<=4 or abs(math.log(s)-math.log(k))>10:
        raise ValueError("unsupported grid scale")
    return s,k,t,r,v,q,(1 if kind=="call" else -1)


def _bound(s,k,t,r,q,sign,early):
    a=s*math.exp(-q*t)
    b=k*math.exp(-r*t)
    return max(0.,sign*(a-b),sign*(s-k) if early else 0.)


def _report(method,style,coarse,fine,tolerance,assumptions,**extra):
    fine=_number(fine)
    gap=_number(abs(fine-coarse))
    if fine<0 or _number(tolerance)<=0:
        raise ValueError("negative estimate or invalid tolerance")
    return dict(method=method,price=fine,coarse=float(coarse),refinement_gap=gap,
                converged=gap<=tolerance,absolute_tolerance=tolerance,
                asset_class="equity_etf_index",exercise=style,
                assumptions=["geometric diffusion","flat continuous rates and yield",*assumptions],**extra)


def trinomial(kind: str, spot: float, strike: float, years: float, rate: float,
              volatility: float, *, yield_rate: float=0., style: str="american",
              steps: int=400, dates: int=1, tolerance: float=.01) -> dict:
    """Paired CRR substeps, with exercise only at full dates. Currency per unit.

    Compare N with 2N full steps. Bermudan dates are equally spaced, exclude
    inception and include expiry. No discrete dividends. See Cox, Ross and
    Rubinstein (1979) and docs/exercise.md for the paired transition.
    """
    s,k,t,r,v,q,sign=_parameters(kind,spot,strike,years,rate,volatility,yield_rate)
    if style not in ("american","european","bermudan") or type(steps)!=int or not 2<=steps<=4000:
        raise ValueError("invalid exercise style or step count")
    if type(dates)!=int or dates<1 or steps%dates or (dates!=1 and style!="bermudan"):
        raise ValueError("exercise dates must divide both grids")

    def solve(n):
        dt=t/n
        h=v*math.sqrt(dt/2)
        p=math.expm1((r-q)*dt/2+h)/math.expm1(2*h)
        if not 0<p<1: raise ValueError("invalid transition, refine time grid")
        d=math.exp(-r*dt)
        payoff=np.maximum(sign*(s*np.exp(2*h*np.arange(-n,n+1))-k),0.)
        values=payoff
        for i in range(n-1,-1,-1):
            values=d*((1-p)**2*values[:-2]+2*p*(1-p)*values[1:-1]+p*p*values[2:])
            if style=="american" or (style=="bermudan" and i>0 and i%(n//dates)==0):
                values=np.maximum(values,payoff[n-i:n+i+1])
        return float(values[0])
    return _report("trinomial",style,solve(steps),solve(2*steps),tolerance,
                   ["paired CRR substeps","no cash dividends"],fine_steps=2*steps,dates=dates if style=="bermudan" else None)


def finite_difference(kind: str, spot: float, strike: float, years: float,
                      rate: float, volatility: float, *, yield_rate: float=0.,
                      style: str="american", steps: int=180, half_grid: int=240,
                      dividends: list[list[float]] | None=None, tolerance: float=.01) -> dict:
    """Log-space Crank-Nicolson with implicit damping and American policy iteration.

    Cash dividends are [year fraction, amount] on exact coarse time nodes.
    A cash payment is capped at available spot. A holder may exercise just
    before the payment. See Reisinger and Witte, arXiv 1012.4976.
    """
    s,k,t,r,v,q,sign=_parameters(kind,spot,strike,years,rate,volatility,yield_rate)
    if style not in ("american","european") or type(steps)!=int or type(half_grid)!=int or not 4<=steps<=1500 or not 12<=half_grid<=1800:
        raise ValueError("invalid grid or style")
    early=style=="american"
    events={}
    for when,amount in ([] if dividends is None else dividends):
        u=_number(when)/t*steps
        i=round(u)
        if abs(u-i)>1e-9 or not 0<i<steps or i in events or not 0<_number(amount)<s:
            raise ValueError("distinct positive cash payments on interior time nodes required")
        events[i]=float(amount)

    def solve(n,m,ratio):
        width=max(1.,abs(math.log(k/s))+abs((r-q-.5*v*v)*t)+7*v*math.sqrt(t))
        dx=width/m
        dt=t/n
        mu=r-q-.5*v*v
        a=.5*((v/dx)**2-mu/dx)
        c=.5*((v/dx)**2+mu/dx)
        if min(a,c)<0 or 1+r*dt<=0:
            raise ValueError("grid cannot resolve drift or discount")
        b=-a-c-r
        grid=s*np.exp(dx*np.arange(-m,m+1))
        obstacle=np.maximum(sign*(grid-k),0.)
        u=obstacle.copy()
        damp=True
        count=0
        pv=0.
        for j in range(n-1,-1,-1):
            sub=2 if damp else 1
            theta=1. if damp else .5
            h=dt/sub
            damp=False
            for step in range(sub):
                tau=(n-j-1)*dt+(step+1)*h
                pv*=math.exp(-r*h)
                # The large-spot asymptote subtracts dividends grown to maturity
                # at the continuous carry, discounted back to this time.
                left=_bound(grid[0],k,tau,r,q,sign,early)
                right=max(0.,sign*(grid[-1]*math.exp(-q*tau)-pv-k*math.exp(-r*tau)),
                          sign*(grid[-1]-k) if early else 0.)
                rhs=u[1:-1]+(1-theta)*h*(a*u[:-2]+b*u[1:-1]+c*u[2:])
                rhs[0]+=theta*h*a*left
                rhs[-1]+=theta*h*c*right
                alpha,beta,gamma=-theta*h*a,1-theta*h*b,-theta*h*c
                x=u[1:-1].copy()
                payoff=obstacle[1:-1]
                active=np.zeros(len(x),bool)
                for iteration in range(len(x)+2 if early else 1):
                    count+=1
                    ab=np.zeros((3,len(x)))
                    ab[0,1:]=np.where(active[:-1],0.,gamma)
                    ab[1]=np.where(active,1.,beta)
                    ab[2,:-1]=np.where(active[1:],0.,alpha)
                    x=solve_banded((1,1),ab,np.where(active,payoff,rhs))
                    if not early: break
                    residual=beta*x-rhs
                    residual[1:]+=alpha*x[:-1]
                    residual[:-1]+=gamma*x[1:]
                    gap=x-payoff
                    if np.max(abs(np.minimum(residual,gap)))<=1e-11*max(s,k):
                        break
                    active=gap<residual
                else:
                    raise ArithmeticError("policy iteration failed")
                u[0],u[-1]=left,right
                u[1:-1]=x
            if j%ratio==0 and j//ratio in events:
                cash=events[j//ratio]
                tau=(n-j)*dt
                pv+=cash*math.exp(-q*tau)
                u=np.interp(np.maximum(grid-cash,0.),np.r_[0.,grid],np.r_[_bound(0,k,tau,r,q,sign,early),u])
                if early:u=np.maximum(u,obstacle)
                damp=True
        return float(u[m]),count

    coarse,_=solve(steps,half_grid,1)
    fine,it=solve(steps*2,half_grid*2,2)
    return _report("finite_difference",style,coarse,fine,tolerance,
                   ["log mesh","cash payments capped at spot","linear ex-dividend interpolation"],
                   fine_steps=2*steps,space_nodes=4*half_grid+1,linear_solves=it)


def least_squares_mc(kind: str, spot: float, strike: float, years: float, rate: float,
                     volatility: float, *, yield_rate: float=0., dates: int=12,
                     paths: int=20000, degree: int=2, seed: int=0,
                     tolerance: float=.25) -> dict:
    """European (one date) or Bermudan price with independent policy evaluation.

    Dates equally divide the life and exclude inception. Paths per sample.
    Training fits discounted continuation only on in-the-money states.
    Inadequate support stops the fit. Precision is conditional on the learned
    policy. See Longstaff and Schwartz (2001), doi 10.1093/rfs/14.1.113.
    """
    s,k,t,r,v,q,sign=_parameters(kind,spot,strike,years,rate,volatility,yield_rate)
    if (not all(type(x)==int for x in (dates,paths,degree,seed)) or not 1<=dates<=128
            or not 100<=paths<=500000 or dates*paths>3000000 or not 1<=degree<=4
            or not 0<=seed<2**32 or _number(tolerance)<=0):
        raise ValueError("invalid simulation budget, seed or tolerance")
    dt=t/dates
    disc=math.exp(-r*dt)
    train_seed,test_seed=np.random.SeedSequence(seed).spawn(2)

    def simulate(stream):
        z=np.random.Generator(np.random.PCG64(stream)).standard_normal((dates,paths))
        z*=v*math.sqrt(dt)
        z+=(r-q-.5*v*v)*dt
        np.cumsum(z,axis=0,out=z)
        np.exp(z,out=z)
        z*=s
        return z

    def apply(stream,fit,policy):
        prices=simulate(stream)
        value=np.maximum(sign*(prices[-1]-k),0.)
        for i in range(dates-2,-1,-1):
            value*=disc
            exercise=sign*(prices[i]-k)
            mask=exercise>0
            x=prices[i,mask]/k-1
            if fit:
                if len(x)<10*(degree+1):
                    raise ValueError("insufficient in-the-money training observations")
                center,scale=x.mean(),x.std()
                if scale==0: raise ValueError("singular regression")
                a=np.polynomial.polynomial.polyvander((x-center)/scale,degree)
                coef,_,rank,sv=np.linalg.lstsq(a,value[mask],rcond=None)
                if rank!=degree+1 or sv[0]>1e9*sv[-1]:
                    raise ValueError("ill-conditioned stopping regression")
                policy[i]=(center,scale,coef)
            center,scale,coef=policy[i]
            predicted=np.polynomial.polynomial.polyval((x-center)/scale,coef)
            if not np.isfinite(predicted).all():raise ArithmeticError("invalid continuation")
            value[mask]=np.where(exercise[mask]>predicted,exercise[mask],value[mask])
        return value*disc

    policy={}
    if dates>1: apply(train_seed,True,policy)
    values=apply(test_seed,False,policy)
    estimate=_number(values.mean())
    se=_number(values.std(ddof=1)/math.sqrt(paths))
    half=1.959963984540054*se
    return dict(price=estimate,standard_error=se,interval=[estimate-half,estimate+half],
                method="least_squares_mc" if dates>1 else "monte_carlo",
                converged=bool(se>0 and np.count_nonzero(values)>=30 and half<=tolerance),absolute_tolerance=tolerance,
                asset_class="equity_etf_index",exercise="bermudan" if dates>1 else "european",
                positive_payoffs=int(np.count_nonzero(values)),seed=seed,training_paths=paths if dates>1 else 0,valuation_paths=paths,
                assumptions=["geometric diffusion","flat continuous rates and yield",
                             "no cash dividends","equally spaced exercise excluding inception",
                             "normal interval conditional on fixed policy, excludes stopping bias"])

