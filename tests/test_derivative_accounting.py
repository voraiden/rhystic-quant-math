import json
from pathlib import Path
import pytest
import rhystic_math.derivatives as d

CASES=json.loads((Path(__file__).resolve().parents[1]/"integrations/v1/accounting.json").read_text())

@pytest.mark.parametrize("name",["settlement","payoff","futures_risk"])
def test_accounting(name):
    case=CASES[name]
    actual=getattr(d,name)(*case["inputs"])
    for key,value in case["expected"].items():
        assert actual[key]==value


def test_risk_limit():
    assert d.target_contracts(100,.29,1,1,1,80)==29
    assert d.target_contracts(100,.29,1,1,5,11)==2
    with pytest.raises(ValueError):
        d.target_contracts(100,.1,0,1,1,10)
    with pytest.raises(ValueError):
        d.futures_risk([1],[2],[True],[3],[4],5)


def test_scenarios():
    legs=[dict(x,years=1.,volatility=.25) for x in CASES["payoff"]["inputs"][0]]
    shocks=[dict(price_shift=20,vol_shift=.01,rate_shift=-.02,elapsed=1.)]
    out=d.reprice(legs,"bsm",100,.02,shocks,costs=7.)
    assert out["pnl"]==[693]
    from scipy.special import ndtr
    import math
    assert out["greeks"]["delta"]==pytest.approx(100*(ndtr(.05125/.25)-ndtr((math.log(100/110)+.05125)/.25)))
    assert d.payoff(legs[:1],[120])["upper_pnl"] is None
    assert d.payoff(legs[1:],[120])["lower_pnl"] is None
    assert d.payoff([legs[0],dict(legs[0],quantity=-1)],[1])["zero_segments"][-1]==[100,None]
    legs[1].update(years=.5,expiry="2029-12-21")
    with pytest.raises(ValueError):
        d.payoff(legs,[100])
    with pytest.raises(ValueError):
        d.reprice(legs,"bsm",100,.02,shocks)
    with pytest.raises(ValueError):
        d.reprice(legs,"black76",100,.02,shocks)
    legs[1].update(style="american")
    with pytest.raises(ValueError):
        d.reprice(legs,"bsm",100,.02,shocks)
