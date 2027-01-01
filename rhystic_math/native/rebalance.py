"""Single-period allocation with linear costs and turnover limits."""
from __future__ import annotations

from typing import Sequence

import numpy as np
from scipy.optimize import linprog, minimize

from . import _validate as v


def constrained_rebalance(mu: Sequence[float], cov: Sequence[Sequence[float]],
                          current: Sequence[float], caps: Sequence[float],
                          costs: Sequence[float], turnover_limit: float,
                          risk_aversion: float = 1.0) -> dict:
    """Maximize expected return less variance penalty and proportional trading costs.

    Use decimal returns and covariance for one holding period. Current weights
    are fully invested and long only. Caps are upper weight bounds. Costs are
    per unit of absolute trade on each side. Turnover is half the L1 change.
    Fees reduce reported return and require a separate cash reserve. Returns
    weights, gross return, variance, turnover, cost, net return, utility and
    an estimated upper bound on utility suboptimality. Rejects infeasibility
    and failed numerical checks. Dense solver for at most 100 assets.

    >>> out = constrained_rebalance([.1, 0], [[.1, 0], [0, .1]], [.5, .5], [.8, .8], [.01, .01], .2)
    >>> round(out["turnover"], 6)
    0.2
    """
    mu = v.vector(mu, "mu")
    n = len(mu)
    if n > 100:
        raise ValueError("at most 100 assets")
    w0, cap, fee = (v.vector(x, key) for x, key in
                    [(current, "current"), (caps, "caps"), (costs, "costs")])
    if any(len(x) != n for x in (w0, cap, fee)):
        raise ValueError("one current weight, cap and cost per asset required")
    if np.any(w0 < 0) or abs(w0.sum()-1) > 1e-10:
        raise ValueError("long-only current weights must sum to one")
    if np.any(cap < 0) or np.any(cap > 1) or np.any(fee < 0):
        raise ValueError("caps must be in [0,1] and costs nonnegative")
    if np.ndim(turnover_limit) or not 0 <= turnover_limit <= 1:
        raise ValueError("one-way turnover limit must be in [0,1]")
    gamma = v.positive(risk_aversion, "risk_aversion")
    if cap.sum() < 1-1e-12 or np.maximum(w0-cap, 0).sum() > turnover_limit+1e-12:
        raise ValueError("infeasible caps or turnover limit")
    c = np.asarray(cov, dtype=float)
    if c.shape != (n,n) or not np.isfinite(c).all():
        raise ValueError("finite square covariance required")
    scale = float(np.max(np.abs(c))) or 1.0
    normalized = c / scale
    if np.max(np.abs(normalized-normalized.T)) > 1e-12:
        raise ValueError("covariance must be symmetric")
    normalized = .5*(normalized + normalized.T)
    if np.linalg.eigvalsh(normalized)[0] < -1e-12:
        raise ValueError("covariance must be positive semidefinite")
    c = normalized * scale
    # Bound absolute trades by auxiliary variables. This keeps all constraints linear.
    eye = np.eye(n)
    one, zero = np.ones(n), np.zeros(n)
    a = np.vstack([np.hstack([eye,-eye]),np.hstack([-eye,-eye]),np.r_[zero,one]])
    b = np.r_[w0,-w0,2*turnover_limit]
    budget = np.r_[one,zero]
    bounds = [(0.,float(u)) for u in cap] + [(0.,1.)]*n
    shifted = mu-mu[0]
    factor = max(float(np.max(np.abs(shifted))), float(np.max(fee)), gamma*float(np.max(np.abs(c)))) or 1.
    if not np.isfinite(factor):
        raise ValueError("overflow in objective scaling")
    q = (gamma*c)/factor
    linear = np.r_[-shifted,fee]/factor

    def gradient(x):
        return linear + np.r_[q @ x[:n], zero]

    def oracle(direction):
        lp = linprog(direction,A_ub=a,b_ub=b,A_eq=budget[None,:],b_eq=[1.],
                     bounds=bounds,method="highs",
                     options={"primal_feasibility_tolerance":1e-9,"dual_feasibility_tolerance":1e-9})
        if not lp.success:
            raise ValueError("no verified feasible allocation: "+lp.message)
        return lp.x

    if np.all(w0 <= cap):
        start = np.r_[w0,zero]
    else:
        start = oracle(np.r_[zero,one])
    constraints = [
        dict(type="eq",fun=lambda x: budget @ x - 1,jac=lambda x: budget),
        dict(type="ineq",fun=lambda x: b-a@x,jac=lambda x: -a),
    ]
    result = minimize(lambda x: .5*x[:n]@q@x[:n]+linear@x, start, jac=gradient,
                      method="SLSQP", bounds=bounds, constraints=constraints,
                      options={"ftol":1e-13,"maxiter":500})
    if not result.success:
        raise ValueError("rebalance solver failed: "+result.message)
    w = result.x[:n]
    trade = np.abs(w-w0)
    turnover = float(trade.sum()/2)
    if (abs(w.sum()-1)>1e-9 or np.any(w<0) or np.any(w>cap+1e-10)
            or turnover>turnover_limit+1e-9):
        raise ValueError("solver violated portfolio constraints")
    x = np.r_[w,trade]
    grad = gradient(x)
    gap = float(grad @ (x-oracle(grad)))
    if not -1e-8 <= gap <= 1e-6:
        raise ValueError("could not certify rebalance optimality")
    gross, cost = float(mu@w), float(fee@trade)
    variance = float(w@c@w)
    if variance < -1e-12*scale:
        raise ValueError("negative portfolio variance")
    variance = max(variance,0.)
    return dict(weights=w.tolist(), gross_return=gross, variance=variance, turnover=turnover,
                cost=cost, net_return=gross-cost, utility=gross-cost-.5*gamma*variance,
                utility_gap=max(0.,gap)*factor)
