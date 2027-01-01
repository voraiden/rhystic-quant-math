"""``rhystic-ai``: chat with a local model, serve the REST API, or export definitions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .agent import Agent, AgentError, is_loopback
from .core import openai_tools, tools


def export(kind: str):
    from .registry import registry
    from .rest import openapi

    definitions = [entry["tool"] for _, entry in sorted(tools().items())]
    return {"jsonschema": lambda: definitions, "openai": lambda: openai_tools(definitions),
            "registry": registry, "openapi": openapi}[kind]()


def _show(tool, arguments, output):
    status = "ok" if output.get("ok") else f"error: {output.get('error')}"
    detail = ""
    if tool == "call_function" and output.get("ok"):
        detail = f" -> {json.dumps(output['result'])[:200]}"
    print(f"  [{tool} {json.dumps(arguments)[:200]}] {status}{detail}", file=sys.stderr)


def review(log_dir: Path) -> int:
    count = 0
    for path in sorted(log_dir.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record.get("event") != "audit":
                continue
            count += 1
            print(f"{record['time']}  {record['model']}\n  request: {record['request']}")
            for call in record["calls"]:
                print(f"  {call['status']}: {call['function']} {json.dumps(call['proposed_arguments'])}")
                detail = call["result"] if call["status"] == "executed" else call["error"]
                print(f"    -> {json.dumps(detail)[:300]}")
    print(f"{count} audited question(s) in {log_dir}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="rhystic-ai", description="Use Rhystic Math with a local model.")
    ap.add_argument("--provider", default="ollama", choices=["ollama", "openai"],
                    help="openai means any OpenAI-compatible server, such as LM Studio")
    ap.add_argument("--model", help="model name as the server lists it")
    ap.add_argument("--url", default="", help="server URL (default: local)")
    ap.add_argument("--prompt", help="ask one question and exit")
    ap.add_argument("--mode", default="auto", choices=["auto", "native", "text"])
    ap.add_argument("--max-steps", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=180)
    ap.add_argument("--num-ctx", type=int, default=8192, help="context window; lower it if GPU memory is short")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--think", action="store_true", help="let reasoning models think (slower)")
    ap.add_argument("--log-dir", default=str(Path.home() / ".rhystic-math" / "logs"))
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--allow-remote", action="store_true", help="permit non-local connections")
    ap.add_argument("--serve", action="store_true", help="run the local REST API")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--export", choices=["jsonschema", "openai", "registry", "openapi"])
    ap.add_argument("--allow-inferred", action="store_true",
                    help="let calls run with values that are not in your question (they are still flagged)")
    ap.add_argument("--review", action="store_true", help="print the audit records of past questions")
    from .review import Review, invoke
    ap.add_argument("--approval", type=Review.load, help="host-confirmed JSON file")
    ap.add_argument("--invoke", type=Path, help="JSON proposal file, requires --approval")
    a = ap.parse_args(argv)
    if a.invoke:
        if not a.approval:
            ap.error("--invoke needs --approval")
        out = invoke(json.loads(a.invoke.read_text(encoding="utf-8-sig")), a.approval)
        print(json.dumps(out))
        return 0 if out["ok"] else 1
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")   # legacy consoles cannot encode every symbol

    if a.export:
        print(json.dumps(export(a.export), indent=1))
        return 0
    if a.review:
        return review(Path(a.log_dir))
    if a.serve:
        from .rest import make_server

        server = make_server(port=a.port, policy=a.approval)
        print(f"Rhystic Math REST API on http://127.0.0.1:{server.server_port}/openapi.json  (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
        return 0
    if not a.model:
        ap.error("--model is required (see: ollama list)")
    if a.url and not is_loopback(a.url) and not a.allow_remote:
        ap.error("that URL is not local; pass --allow-remote if you mean to send prompts off this machine")

    agent = Agent(a.model, a.provider, a.url, a.mode, max(1, min(a.max_steps, 30)), a.timeout, a.num_ctx,
                  a.max_tokens, a.think, None if a.no_log else Path(a.log_dir), _show,
                  allow_inferred=a.allow_inferred, policy=a.approval)
    try:
        if a.prompt:
            print(agent.ask(a.prompt))
            return 0
        print(f"Rhystic Math with {a.model}. Type a question, or 'exit'.")
        while True:
            question = input("> ").strip()
            if question in ("exit", "quit"):
                return 0
            if question:
                try:
                    print(agent.ask(question))
                except AgentError as exc:
                    print(f"rhystic-ai: {exc}", file=sys.stderr)
                except KeyboardInterrupt:
                    print("\ninterrupted", file=sys.stderr)
    except AgentError as exc:
        print(f"rhystic-ai: {exc}", file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        return 130


if __name__ == "__main__":
    sys.exit(main())
