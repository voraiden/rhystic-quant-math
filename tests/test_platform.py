import json

from test_ai import http, serve
from rhystic_math import mcp_server
from rhystic_math.ai import core, rest
from rhystic_math.ai.review import Review, invoke, preview


def test_host_confirmation(tmp_path):
    name = "black_scholes_call"
    args = dict(S=100, K=105, r=0.04, T=1, sigma=-0.25)
    form = preview("Negative volatility example", name, args)
    log = tmp_path / "audit.jsonl"
    assert Review(form, log).run(name, args)["error_kind"] == "confirmation_required"
    form["confirmed"] = True
    policy = Review(form, log)
    assert policy.run(name, args)["error_kind"] == "math_domain"
    form["units"]["sigma"] = "percent"
    assert not Review(form, log).run(name, args)["ok"]
    changed = dict(args, sigma=0.25)
    proposal = dict(name=name, arguments=changed)
    assert not invoke({"function": proposal}, policy)["ok"]
    assert not invoke(dict(name=name, arguments=json.dumps(changed)), policy)["ok"]
    out = mcp_server.call_tool(mcp_server._discovery_tools(policy), "call_function", proposal)
    assert out["_meta"]["rhystic/errorKind"] == "confirmation_required"
    server = rest.make_server(port=0, policy=policy)
    try:
        url = serve(server)
        assert http(f"{url}/functions/{name}", json.dumps(changed).encode())[0] == 400
    finally:
        server.shutdown()
        server.server_close()
    assert all(not json.loads(line)["output"]["ok"] for line in log.read_text().splitlines())


def test_replay_and_discovery():
    assert "variance" in [x["name"] for x in core.search_functions("dispersion")]
    out = core.execute("variance", {"values": [2, 3, 4]})
    assert out["elapsed_ms"] >= 0 and out["verification"]["method"]
    assert core.execute(out["replay"]["name"], out["replay"]["arguments"])["result"] == out["result"]
    assert not core.execute("variance", {"values": [1, 2], "probs": [0.9, 0.9]})["ok"]
    assert not core.execute("min_variance_weights", {"sigma": [[1,2],[3]]})["ok"]
