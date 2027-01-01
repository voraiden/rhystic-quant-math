"""Regression invariants independent of the stored point estimates."""
import json
from pathlib import Path
import runpy

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]/"research"/"studies"


def study(prefix):
    path, = ROOT.glob(prefix+"-*/run.py")
    return runpy.run_path(str(path)), json.loads(path.with_name("results.json").read_text(encoding="utf8"))


def test_selection_calibration():
    code, frozen = study("005")
    results = code["experiment"]()
    assert len(results) == len(frozen["rows"]) == 18
    for row, recorded in zip(results,frozen["rows"]):
        assert not row["flagged"]
        assert row["theoretical"] == pytest.approx(recorded["theoretical"],abs=1e-10)
        if row["method"] == "Sidak" and row["true_sr"] == 0:
            assert row["theoretical"] == pytest.approx(.05,abs=1e-9)


def test_decay_replay():
    code, frozen = study("006")
    results = code["simulate"]()
    assert len(results) == 8
    for actual, expected in zip(results, frozen["rows"]):
        np.testing.assert_allclose(actual["interval"],expected["interval"],atol=1e-10,rtol=0)


def test_historical_vintage_and_forecast_replay():
    code, frozen = study("007")
    report = code["evaluate"]()
    assert report["series_sha256"] == frozen["series_sha256"]
    assert len(report["observations"]) == 40
    for actual, expected in zip(report["observations"],frozen["observations"]):
        assert actual["quarter"] == expected["quarter"]
        assert actual["ar"] == pytest.approx(expected["ar"],abs=1e-10)
    assert report["improvement_supported"] == frozen["improvement_supported"]


def test_simulation_identities():
    code, _ = study("008")
    x = code["run"]()
    spread = x["pairs"]
    for fee in (5,20):
        loss = spread["net_by_bps"]["0"]["mean"] - spread["net_by_bps"][str(fee)]["mean"]
        assert loss == pytest.approx(spread["mean_traded"]*fee/10000,abs=1e-14)
    hedge = x["hedge"]
    assert hedge["weekly"]["mean"]-hedge["weekly_net"]["mean"] == pytest.approx(hedge["mean_fee"])
    assert hedge["weekly"]["std"] < hedge["no_hedge"]["std"]
    assert np.diff(x["execution"]["shortfall"])[0] == pytest.approx(60.)


@pytest.mark.parametrize("path",sorted((ROOT.parents[1]/"notebooks").glob("*.ipynb")),ids=lambda p:p.stem)
def test_notebook_python_cells(path,monkeypatch):
    notebook = json.loads(path.read_text(encoding="utf8"))
    monkeypatch.chdir(path.parent)
    namespace = {}
    ids = set()
    for cell in notebook["cells"]:
        assert cell["id"] not in ids
        ids.add(cell["id"])
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            exec(compile(source,str(path),"exec"),namespace)
