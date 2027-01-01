"""``rhystic_math`` is the primary package; ``qtmath`` must keep working on the same objects."""

import inspect
import json
import subprocess
import sys
from pathlib import Path

import pytest

import qtmath
import rhystic_math as rm
from rhystic_math import _inherited, check, mcp_server

ROOT = Path(__file__).resolve().parent.parent
LEVELS = sorted(p.stem for p in Path(_inherited.__file__).parent.glob("level*.py"))


@pytest.mark.parametrize("name", LEVELS + ["check", "mcp_server"])
def test_old_module_path_is_the_same_object(name):
    old = __import__(f"qtmath.{name}", fromlist=["_"])
    home = f"rhystic_math._inherited.{name}" if name in LEVELS else f"rhystic_math.{name}"
    assert old is sys.modules[home]


def test_every_function_is_in_exactly_one_division():
    modules = [__import__(f"rhystic_math._inherited.{n}", fromlist=["_"]) for n in LEVELS] + [check]
    modules += [__import__(f"rhystic_math.native.{p.stem}", fromlist=["_"])
                for p in (ROOT / "rhystic_math" / "native").glob("[a-z]*.py")]
    expected = {
        name
        for module in modules
        for name, fn in inspect.getmembers(module, inspect.isfunction)
        if fn.__module__ == module.__name__ and not name.startswith("_") and name != "main"
    }
    from rhystic_math.metadata.derivatives import ENTRIES
    assert set(ENTRIES) == set(rm.derivatives.__all__)
    listed = [name for division in rm.DIVISIONS + rm.VERSIONED_DIVISIONS for name in division.__all__]
    for division in rm.VERSIONED_DIVISIONS:
        for name in division.__all__:
            fn = getattr(division, name)
            assert fn is getattr(sys.modules[fn.__module__], name)
            assert fn.__doc__
    assert len(listed) == len(set(listed))
    assert set(listed) == expected


def test_old_top_level_names_match():
    for name in ("black_scholes_call", "kelly_fraction", "max_drawdown", "half_life"):
        assert getattr(qtmath, name) is getattr(rm, name)


def test_every_json_callable_function_is_a_tool():
    functions = {name for division in rm.DIVISIONS for name in division.__all__}
    assert set(mcp_server.build_tools()) == functions - {"gradient_descent", "jensen_gap"}


@pytest.mark.parametrize("module", ["rhystic_math.mcp_server", "qtmath.mcp_server"])
def test_mcp_entry_points(module):
    request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "kelly_bet_fraction", "arguments": {"p": 0.55}}}
    proc = subprocess.run([sys.executable, "-m", module], input=json.dumps(request) + "\n",
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    result = json.loads(proc.stdout)["result"]
    assert float(result["content"][0]["text"]) == pytest.approx(0.10)


@pytest.mark.parametrize("module", ["rhystic_math.check", "qtmath.check"])
def test_check_entry_points(module):
    proc = subprocess.run([sys.executable, "-m", module, str(ROOT / "examples" / "synthetic_returns.csv")],
                          capture_output=True, text=True, timeout=60)
    assert "Verdict" in proc.stdout, proc.stderr
