import numpy as np
import pytest
import rhystic_math as rm
from rhystic_math.ai.core import execute


def example():
    return dict(mu=[.15,.05,0], cov=np.zeros((3,3)).tolist(), current=[.1,.4,.5],
                caps=[.4,.5,.6], costs=[.001]*3, turnover_limit=.5)


def test_zero_risk_linear_allocation_and_transport():
    out = rm.constrained_rebalance(**example())
    np.testing.assert_allclose(out["weights"], [.4,.5,.1], atol=1e-9)
    assert out["cost"] == pytest.approx(.0008)
    assert out["net_return"] == pytest.approx(.0842)
    assert out["utility_gap"] < 1e-9
    assert execute("constrained_rebalance",example())["result"] == out


def test_freeze_and_forced_liquidation():
    args = example()
    args["turnover_limit"] = 0.
    assert rm.constrained_rebalance(**args)["weights"] == pytest.approx(args["current"])
    args.update(caps=[.5,.5,.1], turnover_limit=.4)
    assert rm.constrained_rebalance(**args)["turnover"] == pytest.approx(.4)


@pytest.mark.parametrize("key,value", [
    ("caps",[.3]*3), ("caps",[.4,.6,-.1]), ("costs",[-.002]*3), ("mu",[1.,2.]),
    ("cov",[[1,2,0],[2,1,0],[0,0,1]]), ("turnover_limit",1.1),
    ("current",[.8,.1,.2]), ("risk_aversion",0.)
])
def test_bad_rebalance(key, value):
    args = example()
    args[key] = value
    with pytest.raises(ValueError):
        rm.constrained_rebalance(**args)


def test_impossible_forced_sale():
    args = example()
    args.update(caps=[.5,.5,.1], turnover_limit=.39)
    with pytest.raises(ValueError,match="infeasible"):
        rm.constrained_rebalance(**args)


def test_singular_covariance_against_enumerated_portfolios():
    rng = np.random.default_rng(1729)
    grid = np.array([[i,j,100-i-j] for i in range(101) for j in range(101-i)])/100
    w0 = np.array([.2,.4,.4])
    grid = grid[(grid.max(axis=1)<=.6) & (abs(grid-w0).sum(axis=1)<=.50000001)]
    for _ in range(8):
        a = rng.normal(size=(3,2))*.2
        cov = a @ a.T
        mu = rng.normal(size=3)*.05
        costs = rng.uniform(.001,.01,3)
        out = rm.constrained_rebalance(mu,cov,w0,[.6]*3,costs,.25,2.)
        feasible = grid@mu - np.sum((grid@cov)*grid,axis=1) - np.abs(grid-w0)@costs
        assert out["utility"] >= max(feasible)-1e-8
