"""Bounded research sessions (no model needed)."""

import json

import pytest
from test_ai import call, fake_ollama

from rhystic_math.ai import research

ARGS = {"S": 100, "K": 105, "r": 0.04, "sigma": 0.25, "T": 1}
QUESTION = "Price the call: spot 100, strike 105, rate 4%, volatility 25%, one year."
BASE = {"objective": "Price one call.", "model": "fake:1b", "steps": [QUESTION] * 3,
        "allowed_functions": ["black_scholes_call"], "checkpoint_every": 2}
DONE = {"role": "assistant", "content": "about 9.56"}


@pytest.fixture
def session(tmp_path):
    servers = []

    def make(replies, **settings):
        server, url = fake_ollama(replies, ("tools",))
        servers.append(server)
        path = tmp_path / "config.json"
        path.write_text(json.dumps({**BASE, "url": url, **settings}), encoding="utf-8")
        return research.start(path, tmp_path / "sessions")

    yield make
    for server in servers:
        server.shutdown()
        server.server_close()


def state(folder):
    return json.loads((folder / "state.json").read_text(encoding="utf-8"))


def test_checkpoint_then_resume(session):
    folder = session([DONE])
    assert research.run(folder) == "awaiting_review"
    assert len(state(folder)["results"]) == 2
    assert research.main(["resume", str(folder)]) == 0
    assert state(folder)["status"] == "complete" and len(state(folder)["results"]) == 3
    assert "Unverified model output" in (folder / "report.md").read_text(encoding="utf-8")


def test_stop_file_and_turn_limit(session):
    folder = session([DONE])
    research.main(["stop", str(folder)])
    assert research.run(folder) == "stopped_by_person" and not state(folder)["results"]
    folder2 = session([call("list_divisions", {})], max_total_turns=2, max_turns_per_step=5, steps=[QUESTION])
    research.run(folder2)
    assert state(folder2)["turns"] == 2


def test_time_limit_counts_across_resumes(session):
    folder = session([DONE], max_seconds=1)
    saved = state(folder)
    saved["seconds"] = 2.0
    (folder / "state.json").write_text(json.dumps(saved), encoding="utf-8")
    assert research.run(folder) == "time_limit"


def test_only_permitted_functions_run(session):
    folder = session([call("call_function", {"name": "black_scholes_put", "arguments": ARGS}), DONE], steps=[QUESTION])
    research.run(folder)
    record = state(folder)["results"][0]["calls"][0]
    assert record["status"] == "not_permitted" and record["result"] is None


@pytest.mark.parametrize("change", [
    {"max_total_turns": 10_000}, {"max_seconds": 0}, {"url": "http://example.com:11434"}, {"shell": True},
    {"allowed_functions": ["os_system"]}, {"steps": []}, {"max_steps": 1},
])
def test_unsafe_or_invalid_configurations_are_refused(change):
    with pytest.raises(ValueError):
        research.load_config({**BASE, **change})
