import pytest
from rhystic_math.native.futures import settlement, tick_value, carry_curve, continuous


def test_cash_and_curve():
    assert tick_value(".25","50")=="12.50"
    assert settlement("-2","-5", -2,"1000",".01")["variation_margin"]=="6000.00"
    assert settlement(".005",".015",1,"1",".005")["variation_margin"]=="0.01"
    assert settlement("-.005",".005",1,"1",".005")["variation_margin"]=="0.02"
    with pytest.raises(ValueError):
        settlement("1.01","1.5",1,"10",".25")
    curve=carry_curve(100,[.5,1],[105,-1],.04,.01,.02,.05)
    assert curve[0]["fair"]==pytest.approx(100)
    assert curve[1]["regime"]=="backwardation" and curve[1]["implied_financing"] is None


@pytest.mark.parametrize("adjustment",["unadjusted","ratio","difference"])
def test_roll(adjustment):
    rows=continuous([1,2,3,4],["A","B"],[[100,110],[102,112],[103,114],[104,117]],[2],
                    adjustment=adjustment,multiplier=5,capital=100)
    assert [x["pnl"] for x in rows]==[0,10,10,15]
    assert [x["contract"] for x in rows]==["A","B","B","B"]
    assert rows[1]["adjusted"]==pytest.approx(112 if adjustment=="unadjusted" else 102)
    assert rows[1]["pnl_contract"]=="A"


@pytest.mark.parametrize("rule",["volume","open_interest"])
def test_late_data(rule):
    args=dict(times=[1,2,3,4],symbols=["A","B"],prices=[[-1,5],[-2,6],[-3,7],[-2,8]],
              roll_by=[4],activity=[[10,30],[30,10],[10,20],[0,999]],known_at=[[2,2],[4,4],[4,4],[4,4]],rule=rule)
    rows=continuous(**args)
    assert rows[2]["signal_time"]==1 and rows[1]["trigger"] is None
    assert [x["adjusted"] for x in rows]==[-1,-2,-3,-2]
    with pytest.raises(ValueError):
        continuous(**args,adjustment="ratio")
    args["prices"][-1]=[0,12]
    assert continuous(**args)[:3]==rows[:3]
