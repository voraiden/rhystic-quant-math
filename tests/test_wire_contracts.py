import json
import runpy
from pathlib import Path
import pytest

base = Path(__file__).resolve().parents[1]/"integrations"/"v1"
module = runpy.run_path(str(base/"validate.py"))
validate = module["validate"]
fixtures = json.loads((base/"fixtures.json").read_text())


@pytest.mark.parametrize("name",list(fixtures))
def test_contract(name):
    row = fixtures[name]
    module["Draft202012Validator"].check_schema(module["SCHEMAS"][name])
    validate(row)
    for bad in [dict(row,schema_version="2.0.0"),dict(row,source=None),dict(row,extra=True)]:
        with pytest.raises(ValueError):
            validate(bad)


@pytest.mark.parametrize("k,key,v",[
    ("features","available",["2027-01-01T00:00:00Z"]),("label","end","2028-01-01T00:00:00Z"),
    ("observation","bid",102),("pricing_result","price",float("inf")),
    ("forecast","quantiles",[1,0,2]),("optimization","weights",[.99]),
    ("surface","volatility",[[.1]]),("signal","activation",True),("qwen_tool","tool_id","exec")])
def test_reject(k,key,v):
    with pytest.raises(ValueError):
        validate({**fixtures[k],key:v})
