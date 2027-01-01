"""Bounded research sessions with a local model.

A person writes the objective, the steps and the limits. The model may only search, describe and call the
listed library functions, under the same guard as ``rhystic-ai``. There is no shell, code execution, file
access or network access beyond the model server. Sessions pause for review and their output is
**unverified** until a person checks it.

    rhystic-research start research/sessions/example.json
    rhystic-research stop    SESSION_DIR
    rhystic-research resume  SESSION_DIR      # after reviewing a checkpoint
    rhystic-research review  SESSION_DIR
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from .. import __version__
from .agent import Agent, AgentError, _post, is_loopback
from .core import tools

# Hard ceilings: a configuration may ask for less, never more.
CEILINGS = {"max_steps": 20, "max_turns_per_step": 10, "max_total_turns": 100, "max_seconds": 3600,
            "checkpoint_every": 20}
DEFAULTS = {"approvals": None, "seed": 42, "max_tokens": 1024,
            "provider": "ollama", "url": "", "max_steps": 8, "max_turns_per_step": 6, "max_total_turns": 30,
            "max_seconds": 600, "checkpoint_every": 2}
REQUIRED = ("objective", "model", "steps", "allowed_functions")
BANNER = "> **Unverified model output.** Not reviewed by a person. Do not cite or add to the library unchecked."


def load_config(data: dict) -> dict:
    unknown = sorted(set(data) - set(REQUIRED) - set(DEFAULTS))
    if unknown:
        raise ValueError(f"unknown setting(s): {unknown}")
    missing = [key for key in REQUIRED if not data.get(key)]
    if missing:
        raise ValueError(f"missing setting(s): {missing}")
    config = {**DEFAULTS, **data}
    for key, ceiling in CEILINGS.items():
        if not isinstance(config[key], int) or not 1 <= config[key] <= ceiling:
            raise ValueError(f"{key} must be a whole number from 1 to {ceiling}")
    if not isinstance(config["steps"], list) or len(config["steps"]) > config["max_steps"]:
        raise ValueError("steps must be a list no longer than max_steps")
    if not all(isinstance(q, str) and q.strip() for q in config["steps"]):
        raise ValueError("each step needs a question")
    if type(config["seed"]) is not int or not 0 <= config["seed"] < 2**31:
        raise ValueError("invalid model seed")
    if type(config["max_tokens"]) is not int or not 1 <= config["max_tokens"] <= 4096:
        raise ValueError("invalid token budget")
    if config["approvals"] is not None:
        approvals = config["approvals"]
        if not isinstance(approvals, list) or len(approvals) != len(config["steps"]):
            raise ValueError("provide one approval per question")
        for question, a in zip(config["steps"], approvals):
            if not isinstance(a, dict) or a.get("request") != question:
                raise ValueError("approval request does not match step")
    bad = sorted(set(config["allowed_functions"]) - set(tools()))
    if bad:
        raise ValueError(f"unknown function(s) in allowed_functions: {bad}")
    if config["url"] and not is_loopback(config["url"]):
        raise ValueError("research sessions only use a model server on this machine")
    return config


def _write(path: Path, data) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, default=str) + "\n", encoding="utf-8")
    tmp.replace(path)


def _report(folder: Path, config: dict, state: dict) -> None:
    lines = [f"# Research session {folder.name}", "", BANNER, "", f"**Objective:** {config['objective']}", "",
             f"Status: {state['status']}. Model turns used: {state['turns']} of {config['max_total_turns']}."]
    for i, result in enumerate(state["results"], 1):
        lines += ["", f"## Step {i}", "", f"**Asked:** {result['question']}", "",
                  "**Calls (recorded by code):**"]
        lines += [f"- {c['status']}: `{c['function']}` {json.dumps(c['proposed_arguments'])}"
                  + (f" returned `{json.dumps(c['result'])[:200]}`" if c["status"] == "executed" else "")
                  for c in result["calls"]] or ["- none"]
        lines += ["", "**Model's answer (unverified):**", "", result["answer"]]
    (folder / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(folder: Path) -> str:
    """Run steps until done, a checkpoint, a limit or a stop request. Returns the new status."""
    config = load_config(json.loads((folder / "config.json").read_text(encoding="utf-8")))
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    deadline = time.monotonic() + config["max_seconds"] - state["seconds"]
    started, since_checkpoint = time.monotonic(), 0
    status = "complete"
    while len(state["results"]) < len(config["steps"]):
        turns_left = config["max_total_turns"] - state["turns"]
        if (folder / "STOP").exists():
            status = "stopped_by_person"
            break
        if turns_left <= 0:
            status = "turn_limit"
            break
        if time.monotonic() >= deadline:
            status = "time_limit"
            break
        if since_checkpoint >= config["checkpoint_every"]:
            status = "awaiting_review"
            break
        question = config["steps"][len(state["results"])]
        agent = Agent(config["model"], config["provider"], config["url"],
                      max_steps=min(config["max_turns_per_step"], turns_left), log_dir=folder / "logs",
                      allowed=set(config["allowed_functions"]), deadline=deadline)
        agent.seed = config["seed"]
        agent.max_tokens = config["max_tokens"]
        agent.cancel = lambda: (folder / "STOP").exists()
        if config["approvals"] is not None:
            from .review import Review
            agent.policy = Review(config["approvals"][len(state["results"])], folder / "audit.jsonl")
        agent.context = f"Objective: {config['objective']}"
        try:
            answer = agent.ask(question)
        except (AgentError, KeyboardInterrupt) as exc:
            status = "interrupted" if isinstance(exc, KeyboardInterrupt) else "model_error"
            state["turns"] += agent.turns
            state["error"] = str(exc)
            if agent.cancel():
                status = "stopped_by_person"
            break
        state["turns"] += agent.turns
        state["results"].append({"question": question, "answer": answer, "calls": agent.audit})
        since_checkpoint += 1
        state["seconds"] += time.monotonic() - started
        started = time.monotonic()
        _write(folder / "state.json", state)
    state.update(status=status, seconds=state["seconds"] + time.monotonic() - started)
    _write(folder / "state.json", state)
    _write(folder / "results.json", [c for step in state["results"] for c in step["calls"]])
    _report(folder, config, state)
    return status


def start(config_path: Path, root: Path) -> Path:
    config = load_config(json.loads(config_path.read_text(encoding="utf-8-sig")))
    stamp, number = time.strftime("%Y%m%d-%H%M%S"), 1
    folder = root / stamp
    while folder.exists():
        number += 1
        folder = root / f"{stamp}-{number}"
    folder.mkdir(parents=True)
    _write(folder / "config.json", config)
    record = {"rhystic_math": __version__, "temperature": 0}
    if config["provider"] == "ollama":
        url = (config["url"] or "http://127.0.0.1:11434").rstrip("/")
        try:
            models = _post(f"{url}/api/tags", None, 15).get("models", [])
            record["model_digest"] = next((m.get("digest") for m in models if m["name"] == config["model"]), None)
        except AgentError:
            record["model_digest"] = None
    _write(folder / "state.json", {"status": "new", "turns": 0, "seconds": 0.0, "environment": record, "results": []})
    return folder


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="rhystic-research", description="Bounded research sessions with a local model.")
    ap.add_argument("action", choices=["start", "resume", "stop", "review"])
    ap.add_argument("path", type=Path, help="configuration file for start, otherwise the session folder")
    ap.add_argument("--sessions", type=Path, default=Path.home() / ".rhystic-math" / "research")
    a = ap.parse_args(argv)
    try:
        if a.action == "start":
            folder = start(a.path, a.sessions)
            print(f"session: {folder}\nstop with: rhystic-research stop \"{folder}\"", flush=True)
        else:
            folder = a.path
            if not (folder / "state.json").is_file():
                raise ValueError(f"not a session folder: {folder}")
        if a.action == "stop":
            (folder / "STOP").write_text("stop\n", encoding="utf-8")
            print("stop requested; takes effect before the next step")
            return 0
        if a.action == "review":
            report = folder / "report.md"
            print(report.read_text(encoding="utf-8") if report.is_file() else "no results yet")
            return 0
        if a.action == "resume":
            (folder / "STOP").unlink(missing_ok=True)
        status = run(folder)
        print(f"status: {status}\nreport: {folder / 'report.md'}")
        return 0 if status in ("complete", "awaiting_review") else 1
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"rhystic-research: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
