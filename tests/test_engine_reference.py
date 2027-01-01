import json
from pathlib import Path
import numpy as np
import pytest
import rhystic_math as rm

cases = json.loads((Path(__file__).resolve().parents[1]/"integrations/v1/engine.json").read_text())


@pytest.mark.parametrize("case",cases,ids=lambda c:c["name"])
def test_engine(case):
    actual = getattr(rm,case["name"])(*case["args"])
    expected = case["expected"]
    if case["name"]=="ledoit_wolf_covariance":
        assert actual[1]==expected[1]
        actual,expected=actual[0],expected[0]
    assert np.shape(actual)==np.shape(expected)
    np.testing.assert_allclose(actual,expected,rtol=1e-10,atol=1e-12)
