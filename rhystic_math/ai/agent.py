"""A bounded tool-calling loop for Ollama and OpenAI-compatible local servers."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from .core import DISCOVERY_TOOLS, dispatch, openai_tools, tools
from .guard import Guard, numbers_in

DEFAULT_URLS = {"ollama": "http://127.0.0.1:11434", "openai": "http://127.0.0.1:1234/v1"}
LOOPBACK = {"127.0.0.1", "localhost", "::1"}
MAX_RESULT_CHARS = 4_000

SYSTEM = (
    "You answer quantitative finance questions using the Rhystic Math library. Never compute numbers yourself. "
    "First search_functions, then describe_function, then call_function. State which function produced each number "
    "and the main assumption. If a call fails because of how you formatted it, correct the format and retry. "
    "If it fails because the user's own values are invalid, never substitute different values: report the error "
    "and ask the user. This is education, not trading advice."
)
TEXT_PROTOCOL = (
    "\nYou cannot call tools natively. Reply with exactly one JSON object and nothing else.\n"
    'To use a tool: {"tool": NAME, "arguments": {...}}\nTo answer: {"final": "your answer"}\nTools:\n'
)


class AgentError(RuntimeError):
    """A problem the user can act on: server down, model missing, bad response."""


def is_loopback(url: str) -> bool:
    return (urllib.parse.urlparse(url).hostname or "") in LOOPBACK


def _post(url: str, payload: dict | None, timeout: float) -> dict:
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if os.environ.get("RHYSTIC_AI_API_KEY"):
        headers["Authorization"] = f"Bearer {os.environ['RHYSTIC_AI_API_KEY']}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise AgentError(f"server returned {exc.code}: {exc.read(500).decode('utf-8', 'replace')}") from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
        raise AgentError(f"cannot reach {url}: {exc}. Is the model server running?") from exc
    except json.JSONDecodeError as exc:
        raise AgentError(f"invalid response from {url}") from exc


def _first_json(text: str) -> dict | None:
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                value = decoder.raw_decode(text[i:])[0]
            except json.JSONDecodeError:
                continue
            if isinstance(value, dict) and ("tool" in value or "final" in value):
                return value
    return None


@dataclass
class Agent:
    model: str
    provider: str = "ollama"
    url: str = ""
    mode: str = "auto"            # auto | native | text
    max_steps: int = 8
    timeout: float = 180.0
    num_ctx: int = 8192
    max_tokens: int = 2048
    think: bool = False
    log_dir: Path | None = None
    on_call: object = None        # callable(tool, arguments, output), for display
    messages: list = field(default_factory=list)
    allow_inferred: bool = False  # run calls with values not found in the request
    allowed: set | None = None    # function names that may be called; None means all
    deadline: float | None = None  # time.monotonic() after which no new model turn starts
    context: str = ""             # trusted text from the person, shown to the model and used by the guard
    seed: int = 42
    cancel: object = None
    policy: object = None
    turns: int = 0                # model turns used so far
    audit: list = field(default_factory=list)      # one record per call_function in the last question
    _guard: Guard = field(default_factory=lambda: Guard(""), repr=False)

    def __post_init__(self):
        if self.provider not in DEFAULT_URLS:
            raise AgentError(f"unknown provider '{self.provider}'; choose from {sorted(DEFAULT_URLS)}")
        self.url = (self.url or DEFAULT_URLS[self.provider]).rstrip("/")

    def prepare(self) -> str:
        """Check the model exists and pick native or text mode."""
        if self.provider == "ollama":
            names = [m["name"] for m in _post(f"{self.url}/api/tags", None, 15).get("models", [])]
            if self.model not in names and f"{self.model}:latest" not in names:
                raise AgentError(f"model '{self.model}' is not installed. Installed: {', '.join(names) or 'none'}")
            capabilities = _post(f"{self.url}/api/show", {"model": self.model}, 30).get("capabilities", [])
            if self.mode == "auto":
                self.mode = "native" if "tools" in capabilities else "text"
            elif self.mode == "native" and "tools" not in capabilities:
                raise AgentError(f"model '{self.model}' does not report tool calling; use --mode text")
        elif self.mode == "auto":
            self.mode = "native"
        return self.mode

    def _system(self) -> str:
        if self.mode != "text":
            return SYSTEM
        return SYSTEM + TEXT_PROTOCOL + "\n".join(
            f"- {t['name']}({', '.join(t['inputSchema']['properties'])}): {t['description']}" for t in DISCOVERY_TOOLS)

    def _chat(self) -> dict:
        payload = {"model": self.model, "messages": self.messages, "stream": False}
        if self.mode == "native":
            payload["tools"] = openai_tools(DISCOVERY_TOOLS)
        if self.provider == "ollama":
            payload["options"] = {"seed": self.seed, "num_ctx": self.num_ctx, "num_predict": self.max_tokens, "temperature": 0}
            payload["think"] = self.think
            reply = _post(f"{self.url}/api/chat", payload, self.timeout).get("message")
        else:
            payload.update(max_tokens=self.max_tokens, temperature=0)
            choices = _post(f"{self.url}/chat/completions", payload, self.timeout).get("choices") or [{}]
            reply = choices[0].get("message")
        if not isinstance(reply, dict):
            raise AgentError("the model server returned no message")
        return reply

    def _log(self, event: str, **data) -> None:
        if self.log_dir is None:
            return
        self.log_dir.mkdir(parents=True, exist_ok=True)
        line = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": self.model, "event": event, **data}
        with open(self.log_dir / f"{time.strftime('%Y%m%d')}.jsonl", "a", encoding="utf-8") as handle:
            handle.write(json.dumps(line, default=str) + "\n")

    def _run_tool(self, name: str, arguments) -> str:
        output = self._checked_call(arguments) if name == "call_function" else dispatch(name, arguments)
        self._log("tool", tool=name, arguments=arguments, output=output)
        if self.on_call:
            self.on_call(name, arguments, output)
        text = json.dumps(output)
        return text if len(text) <= MAX_RESULT_CHARS else text[:MAX_RESULT_CHARS] + " ...[truncated]"

    def _checked_call(self, arguments) -> dict:
        """Guard, execute and audit one call_function request."""
        proposed, violations, warnings, inner = arguments, [], [], None
        try:
            outer = json.loads(arguments) if isinstance(arguments, str) else arguments
            inner = outer.get("arguments", {})
            inner = json.loads(inner or "{}") if isinstance(inner, str) else inner
            function = str(outer.get("name", ""))
        except (json.JSONDecodeError, AttributeError):
            function = ""
        if isinstance(inner, dict):
            entry = tools().get(function)
            props = entry["tool"]["inputSchema"]["properties"] if entry else {}
            violations, warnings = self._guard.review(inner, {k: v["default"] for k, v in props.items() if "default" in v})
        if self.allowed is not None and function not in self.allowed:
            output = {"ok": False, "error_kind": "not_permitted",
                      "error": f"'{function}' is not permitted in this session. Permitted: {sorted(self.allowed)}"}
        elif violations and not self.policy:
            output = {"ok": False, "error_kind": "rejected_by_guard", "violations": violations,
                      "error": "Not run: some arguments are not the user's values. Do not adjust or invent values. "
                               "Ask the user for the missing or invalid ones."}
        else:
            output = dispatch("call_function", arguments, self.policy)
            if output.get("error_kind") == "math_domain" and isinstance(inner, dict):
                self._guard.note_math_error(inner)
        warnings.extend(output.get("warnings", []))
        ran = output.get("ok", False)
        self.audit.append({
            "metadata": {k: output[k] for k in ("elapsed_ms", "verification", "replay") if k in output},
            "function": function, "proposed_arguments": inner if inner is not None else proposed,
            "validated_arguments": inner if ran else None, "rejected_arguments": None if ran else inner,
            "result": output.get("result"), "warnings": warnings, "violations": violations,
            "status": "executed" if ran else output.get("error_kind", "invalid_input"),
            "error": output.get("error")})
        return {**output, "warnings": warnings} if warnings else output

    def _finish(self, question: str, answer: str) -> str:
        """Append what the code observed, so a model cannot silently drop a rejection or a warning."""
        notes = []
        for record in self.audit:
            if record["status"] != "executed":
                notes.append(f"{record['function']} was not run or failed ({record['status']}): {record['error']}")
                notes += [f"  {v['code']}: {v['parameter']} requested {v['requested']}, model proposed {v['proposed']}"
                          for v in record["violations"]]
            else:
                notes += [f"{record['function']}: {w}; check it" for w in record["warnings"]]
        if notes:
            answer += "\n\n[Checked by Rhystic Math, not written by the model]\n" + "\n".join(f"- {n}" for n in notes)
        self._log("audit", request=question, calls=self.audit, answer=answer)
        return answer

    def ask(self, question: str) -> str:
        """Answer one question with at most `max_steps` model turns."""
        if not self.messages:
            self.prepare()
            extra = f"\n{self.context}" if self.context else ""
            if self.allowed is not None:
                extra += f"\nOnly these functions may be called: {', '.join(sorted(self.allowed))}."
            self.messages = [{"role": "system", "content": self._system() + extra}]
        checkpoint = len(self.messages)
        earlier = self._guard.current | self._guard.history | numbers_in(self.context)
        self._guard = Guard(question, earlier, self.allow_inferred)
        self.audit = []
        self.messages.append({"role": "user", "content": question})
        self._log("question", text=question, mode=self.mode)
        try:
            for _ in range(self.max_steps):
                if self.cancel and self.cancel():
                    raise AgentError("cancelled")
                if self.deadline is not None:
                    left = self.deadline - time.monotonic()
                    if left <= 0:
                        return self._finish(question, "Stopped at the session time limit without a final answer.")
                    self.timeout = min(self.timeout, max(left, 1.0))
                self.turns += 1
                reply = self._chat()
                if self.cancel and self.cancel():
                    raise AgentError("cancelled")
                if self.deadline and time.monotonic() >= self.deadline:
                    raise AgentError("session deadline reached")
                self.messages.append(reply)
                content = reply.get("content") or ""
                if self.mode == "native":
                    calls = reply.get("tool_calls") or []
                    if len(calls) > 8:
                        raise AgentError("too many calls in one turn")
                    for call in calls:
                        function = call.get("function") or {}
                        result = self._run_tool(str(function.get("name", "")), function.get("arguments", {}))
                        message = {"role": "tool", "content": result}
                        if self.provider == "openai":
                            message["tool_call_id"] = call.get("id", "")
                        else:
                            message["tool_name"] = function.get("name", "")
                        self.messages.append(message)
                    if calls:
                        continue
                    if content.strip():
                        return self._finish(question, content.strip())
                    self.messages.append({"role": "user", "content": "Give your answer or call a tool."})
                    continue
                parsed = _first_json(content)
                if parsed is None:
                    self.messages.append({"role": "user", "content": "Reply with one JSON object as instructed."})
                elif "final" in parsed:
                    return self._finish(question, str(parsed["final"]))
                else:
                    result = self._run_tool(str(parsed["tool"]), parsed.get("arguments", {}))
                    self.messages.append({"role": "user", "content": f"Tool result: {result}"})
        except (KeyboardInterrupt, AgentError) as exc:
            del self.messages[checkpoint:]
            self._log("interrupted" if isinstance(exc, KeyboardInterrupt) else "error", text=str(exc))
            raise
        self._log("step_limit", steps=self.max_steps)
        return self._finish(question, f"Stopped after {self.max_steps} model turns without a final answer.")
