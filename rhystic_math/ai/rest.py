"""Local REST API with an OpenAPI description. Loopback only unless explicitly overridden."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .. import __version__
from .agent import LOOPBACK
from .core import execute, describe_function, list_divisions, search_functions, tools

MAX_BODY = 1_000_000


def openapi(discovery: bool = False) -> dict:
    """OpenAPI 3.1 document: one operation per function, or a small discovery set."""
    ok = {"200": {"description": "Result", "content": {"application/json": {"schema": {"type": "object"}}}},
          "400": {"description": "Invalid arguments or input"}}

    def body(schema):
        return {"required": True, "content": {"application/json": {"schema": schema}}}

    def query(name, required=False):
        return {"name": name, "in": "query", "required": required, "schema": {"type": "string"}}

    paths = {
        "/divisions": {"get": {"operationId": "list_divisions", "summary": "List research divisions", "responses": ok}},
        "/functions": {"get": {"operationId": "search_functions", "summary": "Search functions",
                               "parameters": [query("q"), query("division")], "responses": ok}},
    }
    if discovery:
        paths["/functions/{name}"] = {
            "parameters": [{"name": "name", "in": "path", "required": True, "schema": {"type": "string"}}],
            "get": {"operationId": "describe_function", "summary": "Describe a function", "responses": ok},
            "post": {"operationId": "call_function", "summary": "Run a function with a JSON object of arguments",
                     "requestBody": body({"type": "object"}), "responses": ok},
        }
    else:
        for name, entry in sorted(tools().items()):
            tool = entry["tool"]
            paths[f"/functions/{name}"] = {"post": {"operationId": name, "summary": tool["title"],
                                                    "description": tool["description"],
                                                    "requestBody": body(tool["inputSchema"]), "responses": ok}}
    return {"openapi": "3.1.0", "info": {"title": "Rhystic Math", "version": __version__,
            "description": "Local quantitative finance functions. Educational, not financial advice."}, "paths": paths}


class Handler(BaseHTTPRequestHandler):
    server_version = "RhysticMath"
    timeout = 30
    allow_remote = False

    def log_message(self, *args):
        pass

    def _send(self, status: int, payload) -> None:
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _host_ok(self) -> bool:
        """Reject other Host headers, which blocks DNS-rebinding from web pages."""
        host = urlparse(f"//{self.headers.get('Host', '')}").hostname
        if self.allow_remote or host in LOOPBACK:
            return True
        self._send(403, {"ok": False, "error": "forbidden host"})
        return False

    def do_GET(self):
        if not self._host_ok():
            return
        url = urlparse(self.path)
        args = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/openapi.json":
            self._send(200, openapi())
        elif url.path == "/openapi-discovery.json":
            self._send(200, openapi(discovery=True))
        elif url.path == "/divisions":
            self._send(200, list_divisions())
        elif url.path == "/functions":
            self._send(200, search_functions(args.get("q", ""), args.get("division", ""), 40))
        elif url.path.startswith("/functions/"):
            found = describe_function(url.path.split("/", 2)[2])
            self._send(404 if "error" in found else 200, found)
        else:
            self._send(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        if not self._host_ok():
            return
        if not self.path.startswith("/functions/"):
            return self._send(404, {"ok": False, "error": "not found"})
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            return self._send(415, {"ok": False, "error": "Content-Type must be application/json"})
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self._send(411, {"ok": False, "error": "Content-Length required"})
        if not 0 <= length <= MAX_BODY:
            return self._send(413, {"ok": False, "error": "request body too large"})
        try:
            arguments = json.loads(self.rfile.read(length) or b"{}")
        except (json.JSONDecodeError, UnicodeDecodeError, RecursionError):
            return self._send(400, {"ok": False, "error": "body is not valid JSON"})
        name = self.path.split("/", 2)[2]
        if name not in tools():
            return self._send(404, {"ok": False, "error": f"unknown function '{name}'"})
        out = (self.policy.run if self.policy else execute)(name, arguments)
        self._send(200 if out["ok"] else 400, out)


def make_server(host: str = "127.0.0.1", port: int = 8765, allow_remote: bool = False, policy=None) -> ThreadingHTTPServer:
    if host not in LOOPBACK and not allow_remote:
        raise ValueError(f"refusing to listen on {host}; pass --allow-remote to expose the service")
    tools()
    handler = type("BoundHandler", (Handler,), {"allow_remote": allow_remote, "policy": policy})
    return ThreadingHTTPServer((host, port), handler)
