"""AI integration: validation, cross-interface consistency, REST and the agent loop (no model needed)."""

import json
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

import rhystic_math as rm
from rhystic_math.ai import agent as agent_module
from rhystic_math.ai import core, registry, rest

ROOT = Path(__file__).resolve().parent.parent
CASES = [
    ("black_scholes_call", {"S": 100, "K": 100, "r": 0.05, "sigma": 0.2, "T": 1}),
    ("kelly_bet_fraction", {"p": 0.55, "b": 1}),
    ("sharpe_t_stat", {"sharpe": 0.2, "periods": 36}),
    ("max_drawdown", {"equity": [100, 120, 90, 130]}),
]


def serve(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}"


@pytest.fixture(scope="module")
def api():
    server = rest.make_server(port=0)
    yield serve(server)
    server.shutdown()
    server.server_close()


def http(url, body=None, headers=None):
    headers = {"Content-Type": "application/json"} if headers is None else headers
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=20) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as exc:
        return exc.code, json.load(exc)


@pytest.mark.parametrize("name, args", CASES)
def test_python_mcp_rest_and_agent_dispatch_agree(api, name, args):
    direct = core.tools()[name]["fn"](**args)
    message = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}}
    proc = subprocess.run([sys.executable, "-m", "rhystic_math.mcp_server"], input=json.dumps(message) + "\n",
                          capture_output=True, text=True, timeout=60)
    over_mcp = json.loads(json.loads(proc.stdout)["result"]["content"][0]["text"])
    status, over_rest = http(f"{api}/functions/{name}", json.dumps(args).encode())
    via_agent = core.dispatch("call_function", {"name": name, "arguments": json.dumps(args)})
    assert status == 200
    for value in (over_mcp, over_rest["result"], via_agent["result"]):
        assert value == pytest.approx(direct)


def test_cli_matches_python():
    path = ROOT / "examples" / "synthetic_returns.csv"
    proc = subprocess.run([sys.executable, "-W", "error::RuntimeWarning", "-m", "rhystic_math.check", str(path), "--json"],
                          capture_output=True, text=True, timeout=60)
    values = [float(line) for line in path.read_text().split()[1:]]
    direct = core.execute("check_strategy", {"returns": values})["result"]
    assert json.loads(proc.stdout)["sharpe"] == pytest.approx(direct["sharpe"])


@pytest.mark.parametrize("name, args, message", [
    ("kelly_bet_fraction", {}, "missing"),
    ("kelly_bet_fraction", {"p": "0.5"}, "type"),
    ("kelly_bet_fraction", {"p": True}, "type"),
    ("kelly_bet_fraction", {"p": 0.5, "extra": 1}, "unknown"),
    ("kelly_bet_fraction", {"p": float("nan")}, "finite"),
    ("kelly_bet_fraction", [0.5], "object"),
    ("black_scholes_call", {"S": 100, "K": 100, "r": 0.05, "sigma": -0.2, "T": 1}, "sigma"),
    ("simulate_gbm", {"s0": 100, "mu": 0, "sigma": 0.2, "t": 1, "n_steps": 100_000, "n_paths": 100_000}, "too large"),
    ("coupon_collector_expectation", {"n": 10**12}, "limit"),
    ("no_such_function", {}, "Unknown"),
])
def test_bad_calls_fail_cleanly(name, args, message):
    out = core.execute(name, args)
    assert not out["ok"] and message in out["error"]


@pytest.mark.parametrize("tool, args", [("nope", {}), ("call_function", "{broken"), ("call_function", 3)])
def test_dispatch_never_raises(tool, args):
    assert core.dispatch(tool, args)["ok"] is False


def test_discovery_finds_functions():
    assert core.search_functions("kelly bet size")[0]["name"] == "kelly_bet_fraction"
    assert core.describe_function("black_scholes_call")["input_schema"]["required"]
    assert len(core.DISCOVERY_TOOLS) == 4


def test_registry_covers_every_function():
    records = registry.registry()
    assert {r["name"] for r in records} == {n for d in rm.DIVISIONS for n in d.__all__}
    assert all(r["definition"] and r["verification"]["status"] for r in records)


def test_rest_rejects_bad_requests(api):
    url = f"{api}/functions/kelly_bet_fraction"
    assert http(url, b"{broken")[0] == 400
    assert http(url, b'{"p": 0.5}', {"Content-Type": "text/plain"})[0] == 415
    assert http(url, b'{"p": 0.5}', {"Content-Type": "application/json", "Host": "evil.example"})[0] == 403
    assert http(f"{api}/functions/nope", b"{}")[0] == 404
    assert http(url, b'{"p": 2}')[0] == 400


def test_rest_openapi_and_loopback_default(api):
    status, spec = http(f"{api}/openapi.json")
    assert status == 200 and len(spec["paths"]) == len(core.tools()) + 2
    assert len(http(f"{api}/openapi-discovery.json")[1]["paths"]) == 3
    with pytest.raises(ValueError):
        rest.make_server(host="0.0.0.0", port=0)


def fake_ollama(replies, capabilities=("tools",)):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, payload):
            data = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self._send({"models": [{"name": "fake:1b"}]})

        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            if self.path == "/api/show":
                self._send({"capabilities": list(capabilities)})
            else:
                self._send({"message": replies.pop(0) if len(replies) > 1 else replies[0]})

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    return server, serve(server)


def call(name, arguments):
    return {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": name, "arguments": arguments}}]}


def run_agent(replies, tmp_path, **options):
    options_question = options.pop("question", "question")
    server, url = fake_ollama(replies, options.pop("capabilities", ("tools",)))
    try:
        bot = agent_module.Agent("fake:1b", url=url, log_dir=tmp_path, **options)
        return bot.ask(options_question), bot
    finally:
        server.shutdown()
        server.server_close()


def test_agent_recovers_from_a_bad_call(tmp_path):
    replies = [call("call_function", {"name": "kelly_bet_fraction", "arguments": {"p": "x"}}),
               call("call_function", {"name": "kelly_bet_fraction", "arguments": {"p": 0.55}}),
               {"role": "assistant", "content": "10%"}]
    answer, bot = run_agent(replies, tmp_path, question="Kelly bet size with p 0.55, odds 1")
    results = [json.loads(m["content"]) for m in bot.messages if m["role"] == "tool"]
    assert answer.startswith("10%") and "Checked by Rhystic Math" in answer and [r["ok"] for r in results] == [False, True]
    assert '"event": "tool"' in next(tmp_path.glob("*.jsonl")).read_text(encoding="utf-8")


def test_agent_loop_is_bounded(tmp_path):
    answer, _ = run_agent([call("list_divisions", {})], tmp_path, max_steps=3)
    assert "Stopped after 3" in answer


def test_agent_text_mode_for_models_without_tools(tmp_path):
    replies = [{"role": "assistant", "content": 'ok {"tool": "list_divisions", "arguments": {}}'},
               {"role": "assistant", "content": '{"final": "done"}'}]
    answer, bot = run_agent(replies, tmp_path, capabilities=())
    assert answer == "done" and bot.mode == "text"


def test_agent_reports_missing_model_and_dead_server():
    server, url = fake_ollama([{}])
    with pytest.raises(agent_module.AgentError, match="not installed"):
        agent_module.Agent("other", url=url).ask("q")
    server.shutdown()
    server.server_close()
    with pytest.raises(agent_module.AgentError, match="cannot reach"):
        agent_module.Agent("fake:1b", url=url, timeout=5).ask("q")


def test_interrupt_leaves_history_clean(tmp_path, monkeypatch):
    def interrupt(*_):
        raise KeyboardInterrupt

    bot = agent_module.Agent("m", log_dir=tmp_path)
    bot.messages = [{"role": "system", "content": "s"}]
    monkeypatch.setattr(bot, "_chat", interrupt)
    with pytest.raises(KeyboardInterrupt):
        bot.ask("q")
    assert len(bot.messages) == 1


def test_mcp_discovery_mode():
    lines = [{"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
             {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
              "params": {"name": "call_function", "arguments": {"name": "kelly_bet_fraction", "arguments": {"p": 0.55}}}}]
    proc = subprocess.run([sys.executable, "-m", "rhystic_math.mcp_server", "--discovery"],
                          input="\n".join(map(json.dumps, lines)) + "\n", capture_output=True, text=True, timeout=60)
    first, second = map(json.loads, proc.stdout.splitlines())
    assert len(first["result"]["tools"]) == 4
    assert float(second["result"]["content"][0]["text"]) == pytest.approx(0.1)


def test_text_outputs_are_safe_json():
    json.dumps(registry.registry(), allow_nan=False)
