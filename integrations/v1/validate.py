"""Strict wire checks. Validate before routing to a versioned, approved consumer."""
from datetime import datetime
import json
import math
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker, ValidationError

BASE = Path(__file__).parent
SCHEMAS = {p.name.split(".")[0]:json.loads(p.read_text()) for p in BASE.glob("*.schema.json")}


def validate(row: dict) -> None:
    """Reject invalid envelopes and inconsistent clocks, dimensions or ranges."""
    def require(ok):
        if not ok:
            raise ValueError("invalid contract, chronology or shape")

    def time(s):
        return datetime.fromisoformat(s.replace("Z","+00:00"))

    def finite(v):
        if isinstance(v, dict):
            return all(map(finite,v.values()))
        if isinstance(v,list):
            return all(map(finite,v))
        return (abs(v) <= 2**53-1 if type(v) is int else
                math.isfinite(v) if type(v) is float else type(v) in (str,bool))

    require(isinstance(row,dict) and finite(row))
    k = row.get("type")
    require(isinstance(k,str) and k in SCHEMAS)
    try:
        Draft202012Validator(SCHEMAS[k],format_checker=FormatChecker()).validate(row)
    except ValidationError as e:
        raise ValueError(e.message) from e
    now = time(row["as_of"])
    for field in ("training_end","available","observed"):
        if isinstance(row.get(field),str):
            require(time(row[field])<=now)
    if "expires" in row:
        require(time(row["expires"])>now)
    if k=="observation":
        require(time(row["observed"])<=time(row["available"]) and row["bid"]<=row["ask"])
    if k=="label":
        require(time(row["start"])<time(row["end"])<=time(row["available"]))
    if k=="features":
        n=len(row["names"])
        require(n==len(set(row["names"]))==len(row["units"]))
        require(len(row["available"])==len(row["decisions"])==len(row["values"]))
        for a,d,v in zip(row["available"],row["decisions"],row["values"]):
            require(time(a)<=time(d)<=now and len(v)==n)
    if k=="pricing_request":
        require(row["volatility"]>=0 and (row["model"]=="bachelier" or min(row["underlying"],row["strike"])>0))
        require(row["model"]=="bsm" or row["yield_rate"]==0)
    if k=="pricing_result":
        require(row["converged"] and row["price"]>=0)
    if k=="surface":
        require(row["axes"]==["expiry","strike"] and row["valid"])
        for values in [row["years"],row["strikes"]]:
            require(values==sorted(set(values)) and min(values)>0)
        require(len(row["years"])==len(row["volatility"]))
        require(all(len(v)==len(row["strikes"]) and min(v)>=0 for v in row["volatility"]))
    if k=="forecast":
        levels=row["levels"]
        require(len(levels)==len(row["quantiles"]) and levels==sorted(set(levels)))
        require(0<min(levels)<=max(levels)<1 and sorted(row["quantiles"])==row["quantiles"])
    if k=="optimization":
        require(len(row["assets"])==len(set(row["assets"]))==len(row["weights"]))
        require(abs(sum(row["weights"])-1)<1e-9 and min(row["weights"])>=0)
        require(min(row[x] for x in ["cost","utility_gap","variance","turnover"])>=0)
    if k=="risk":
        require(0<row["confidence"]<1 and 0<=row["drawdown"]<=1)
    if k=="evaluation":
        require(len(row["interval"])==2 and row["interval"][0]<=row["interval"][1])
    if k=="qwen_tool":
        require(row["tool_id"]=="math.v1.tick_value")
        args=row["arguments"]
        require(min(args.values())>0 and math.isclose(row["result"],args["multiplier"]*args["tick"],rel_tol=1e-12))


if __name__=="__main__":
    for fixture in json.loads((BASE/"fixtures.json").read_text()).values():
        validate(fixture)
