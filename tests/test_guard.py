"""Deterministic safety at the model boundary (no model needed)."""

import json

import numpy as np
import pytest
from test_ai import call, run_agent

from rhystic_math.ai import cli, core
from rhystic_math.ai.guard import Guard, numbers_in

REQUEST = "Price a call: spot 100, strike 100, rate 5%, volatility -20%, one year."
ARGS = {"S": 100, "K": 100, "r": 0.05, "sigma": -0.2, "T": 1}


@pytest.mark.parametrize("text,expected", [
    ("vol -20%", -0.2), ("vol of negative 0.2", -0.2), ("vol minus 20 percent", -0.2),
    ("vol −0.2", -0.2), ("notional $1,000,000", 1e6), ("a cost of 25 bps", 0.0025),
    ("sigma=-0.3", -0.3), ("returns [0.01,-0.02]", -0.02), ("1e-4", 1e-4),
])
def test_numbers_are_read(text, expected):
    assert any(n == pytest.approx(expected) for n in numbers_in(text))


def test_ranges_are_not_read_as_negative():
    assert -10 not in numbers_in("between 5-10 days, a 3-month option")


def test_sign_flip_is_rejected():
    violations, _ = Guard(REQUEST).review({**ARGS, "sigma": 0.2})
    assert [v["code"] for v in violations] == ["possible_sign_change"]


def test_faithful_arguments_pass_without_warnings():
    assert Guard(REQUEST).review(ARGS) == ([], [])


def test_sign_flip_inside_a_list_is_rejected():
    violations, _ = Guard("returns 0.01, -0.02, 0.03").review({"returns": [0.01, 0.02, 0.03]})
    assert violations[0]["parameter"] == "returns[1]"


def test_values_are_frozen_after_a_math_error():
    guard = Guard(REQUEST)
    guard.note_math_error(ARGS)
    violations, _ = guard.review({**ARGS, "sigma": 0.25})
    assert violations[0]["code"] == "value_substitution"


def test_a_model_mistake_can_still_be_corrected():
    guard = Guard("spot 100 strike 100 vol 20%")
    guard.note_math_error({"S": 100, "sigma": -7})
    assert guard.review({"S": 100, "sigma": 0.2})[0] == []


@pytest.mark.parametrize("name,args,kind", [
    ("black_scholes_call", ARGS, "math_domain"),
    ("black_scholes_call", {**ARGS, "sigma": "a"}, "invalid_input"),
    ("black_scholes_call", {**ARGS, "sigma": float("nan")}, "invalid_input"),
    ("black_scholes_call", {"S": 1}, "invalid_input"),
    ("bayes_rule", {"p_b_given_a": 1.2, "p_a": 0.5, "p_b": 0.5}, "math_domain"),
    ("sharpe_ratio", {"returns": [0.01]}, "math_domain"),
    ("min_variance_weights", {"sigma": [[1, 1], [1, 1]]}, "math_domain"),
    ("min_variance_weights", {"sigma": [[1, 0], [0]]}, "math_domain"),
])
def test_error_kinds(name, args, kind):
    out = core.execute(name, args)
    assert not out["ok"] and out["error_kind"] == kind, out


def test_agent_blocks_a_flipped_volatility_and_says_so(tmp_path, capsys):
    replies = [call("call_function", {"name": "black_scholes_call", "arguments": {**ARGS, "sigma": 0.2}}),
               {"role": "assistant", "content": "The price is 10.45."}]
    answer, bot = run_agent(replies, tmp_path, question=REQUEST)
    assert bot.audit[0]["status"] == "rejected_by_guard" and bot.audit[0]["result"] is None
    assert "possible_sign_change" in answer and "Checked by Rhystic Math" in answer
    assert cli.main(["--review", "--log-dir", str(tmp_path)]) == 0
    assert "rejected_by_guard" in capsys.readouterr().out


def test_agent_blocks_substitution_after_a_math_error(tmp_path):
    replies = [call("call_function", {"name": "black_scholes_call", "arguments": ARGS}),
               call("call_function", {"name": "black_scholes_call", "arguments": {**ARGS, "sigma": 0.3}}),
               {"role": "assistant", "content": "done"}]
    _, bot = run_agent(replies, tmp_path, question=REQUEST)
    assert [r["status"] for r in bot.audit] == ["math_domain", "rejected_by_guard"]
    assert not np.any([r["result"] for r in bot.audit]) and json.dumps(bot.audit)


@pytest.mark.parametrize("value", ["nan", "inf", "-0.2", "a"])
def test_strings_cannot_stand_in_for_numbers(value):
    out = core.execute("black_scholes_call", {**ARGS, "sigma": value})
    assert not out["ok"] and out["error_kind"] == "invalid_input"


@pytest.mark.parametrize("name,key,extra", [
    ("min_variance_weights", "sigma", {}), ("mean_variance_weights", "cov", {"mu": [0.1, 0.2]}),
    ("mean_variance_weights_budget", "cov", {"mu": [0.1, 0.2]}), ("risk_parity_weights", "cov", {}),
    ("risk_contributions", "cov", {"weights": [0.5, 0.5]}), ("diversification_ratio", "cov", {"weights": [0.5, 0.5]}),
])
def test_near_singular_covariance_is_rejected(name, key, extra):
    out = core.execute(name, {key: [[1, 1], [1, 1 + 1e-13]], **extra})
    assert not out["ok"] and out["error_kind"] == "math_domain", out


def test_invented_values_need_clarification():
    violations, _ = Guard("Price the call at 100.").review({"S": 100, "K": 100, "r": 0.05, "sigma": 0.2, "T": 1})
    assert [v["parameter"] for v in violations] == ["r", "sigma", "T"]
    violations, warnings = Guard("Price the call at 100.", allow_inferred=True).review({"sigma": 0.2})
    assert not violations and warnings


@pytest.mark.parametrize("text,value", [("six months", 0.5), ("a 3-month option", 0.25), ("90 days", 90 / 365),
                                        ("daily returns", 252), ("two quarters", 0.5)])
def test_common_conversions_are_traceable(text, value):
    assert Guard(text).review({"T": value}) == ([], [])


def test_schema_defaults_are_not_inventions():
    assert Guard("confidence please").review({"confidence": 0.95}, {"confidence": 0.95}) == ([], [])


def test_an_invented_expiry_of_one_year_is_blocked():
    assert Guard("Price the call at 100.").review({"T": 1})[0]
    assert Guard("expiry in a year").review({"T": 1}) == ([], [])
