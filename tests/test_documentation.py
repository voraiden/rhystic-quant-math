"""Docs, examples and verification scripts must agree with the code."""

import json
import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES = sorted((ROOT / "docs" / "divisions").glob("[0-9]*.md"))


def test_generated_docs_are_current():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_docs.py"), "--check"],
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr


@pytest.mark.parametrize("page", PAGES + [ROOT / "README.md", ROOT / "docs" / "tutorials" / "getting-started.md",
                                  ROOT / "docs" / "ai-integration" / "custom-agents.md"],
                         ids=lambda p: p.stem)
def test_python_snippets_run(page):
    namespace = {}
    for block in re.findall(r"```python\n(.*?)```", page.read_text(encoding="utf-8"), re.S):
        exec(compile(block, str(page), "exec"), namespace)


def test_fifty_formulas_each_appear_once():
    ids = [f["id"] for f in json.loads((ROOT / "data" / "formulas.json").read_text(encoding="utf-8"))]
    headings = [h for p in PAGES for h in re.findall(r"(?m)^### ([IVX]+\.\d+) ", p.read_text(encoding="utf-8"))]
    assert len(ids) == 50 and sorted(ids) == sorted(headings)


def test_black_scholes_matches_numerical_integration():
    count, worst = runpy.run_path(str(ROOT / "benchmarks" / "verify_black_scholes.py"))["run"]()
    assert count == 360 and worst < 1e-8


@pytest.mark.parametrize("name", ["selection_bias", "volatility_drag", "ai/custom_agent", "ai/rest_client"])
def test_examples_run(name):
    proc = subprocess.run([sys.executable, str(ROOT / "examples" / f"{name}.py")], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
