import numpy as np
import pytest
import rhystic_math as rm
from rhystic_math.ai.core import execute


def sample():
    return dict(scores=[[1,2,3],[3,2,1],[1,3,2]],
                prices=[[1,1,1],[1,1,1],[1,2,3],[1,4,9],[1,8,27]], horizon=1,lags=0)


def test_delay_and_prefix():
    args = sample()
    first = rm.rank_ic(**args)
    np.testing.assert_allclose(first["ic"], [1.,-1.,.5])
    assert execute("rank_ic",args)["result"] == first
    args["prices"][0] = [10.,1.,.1]
    assert rm.rank_ic(**args) == first
    args["prices"][-1] = [7.,1.,15.]
    assert rm.rank_ic(**args)["ic"][:2] == first["ic"][:2]


@pytest.mark.parametrize("field,value", [
    ("delay",0), ("horizon",0), ("lags",3), ("scores",[[1,1,1]]*3),
    ("prices",[[1,1,1]]*5), ("prices",[[1,2,3]]*4), ("scores",[[1,2,3]]*2)
])
def test_reject_invalid_ic(field, value):
    args = sample()
    args[field] = value
    with pytest.raises(ValueError):
        rm.rank_ic(**args)


def test_overlap_bandwidth():
    with pytest.raises(ValueError):
        rm.rank_ic([[1,2,3]]*5, np.ones((8,3)), 2, 0)
