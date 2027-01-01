# AI Integration Center

Use the same Python implementation for local experiments and tool calls. Start inside a checkout with a virtual environment active.

```sh
python -m pip install -e ".[dev]"
rhystic-mcp --discovery
```

The MCP server waits for JSON-RPC over standard input. Run one server per client. To start REST separately use the following command.

```sh
rhystic-ai --serve
```

Read GET /openapi-discovery.json on http://127.0.0.1:8765 for the small contract or /openapi.json for all operations. GET /functions?q=volatility and GET /functions/black_scholes_call precede POST /functions/black_scholes_call with a JSON object and application/json. Pass a division as the division query parameter. Keep both servers local.

## Discovery and approval

Use list_divisions, search_functions, describe_function and call_function. Search combines keywords with a small set of concept synonyms. Filter with division. The registry exposes signatures, units, domains, references, provenance and verification. Inspect the original request against every proposed argument, including signs, omissions, units, array ordering and simulation seeds. If unclear, ask the person and leave confirmed false.

```python
import json
from pathlib import Path
from rhystic_math.ai.core import describe_function, search_functions, openai_tools, tools
from rhystic_math.ai.review import preview
name = "black_scholes_call"
print(search_functions("call", division="Asset Pricing"))
print(describe_function(name))
print(openai_tools([tools()[name]["tool"]]))
args = dict(S=100, K=105, r=0.04, sigma=0.25, T=1)
form = preview("Call, spot 100 strike 105 rate 4% volatility 25% one year", name, args)
Path("approval.local.json").write_text(json.dumps(form, indent=2))
Path("proposal.local.json").write_text(json.dumps(dict(name=name, arguments=args)))
```

Inspect the file and set confirmed to true yourself. Keep approvals and their adjacent audit logs private and outside model write access. An approval permits repeated identical calls until the process stops. A recorded request is context for human inspection. Software cannot certify prose, infer missing units or authenticate a person editing a file.

```sh
rhystic-ai --approval approval.local.json --invoke proposal.local.json
rhystic-ai --approval approval.local.json --serve
rhystic-mcp --approval approval.local.json
rhystic-ai --model qwen3.5:9b --approval approval.local.json
```

Use review.invoke(call, Review.load(path)) for named JSON or a function wrapper with JSON string arguments. Direct SDK core.execute and servers started without an approval retain legacy execution. Model guards alone can miss substitutions. For untrusted proposals always configure approval and isolate filesystem access.

## Client matrix

| Client | Evidence | Setup |
|---|---|---|
| Python, stdio MCP, REST | Tested locally | Commands above |
| Claude Code | Protocol-compatible, untested | claude mcp add rhystic-math -- rhystic-mcp --discovery |
| Codex | Protocol-compatible, untested | codex mcp add rhystic-math -- rhystic-mcp --discovery |
| Claude Desktop | Protocol-compatible, untested | Merge JSON below in Developer settings |
| Cursor | Protocol-compatible, untested | Merge in ~/.cursor/mcp.json |
| Gemini CLI | Protocol-compatible, untested | Merge in ~/.gemini/settings.json |
| OpenCode | Protocol-compatible, untested | Use second JSON below in opencode.json |
| LM Studio | Protocol-compatible, untested | Use mcp.json or local OpenAI mode |
| Open WebUI | Experimental, untested | Import loopback openapi-discovery.json as an OpenAPI tool only when the server shares the host |
| OpenAI-compatible applications | Experimental | Supply discovery tools and route function calls to review.invoke |
| Ollama and Qwen | Experimental | Local evaluation only |
| Hosted clients requiring public endpoints | Unsupported | No public server |

```json
{"mcpServers":{"rhystic-math":{"command":"rhystic-mcp","args":["--discovery"]}}}
```

```json
{"mcp":{"rhystic-math":{"type":"local","command":["rhystic-mcp","--discovery"],"enabled":true}}}
```

## Local research

```sh
ollama list
rhystic-ai --provider openai --url http://127.0.0.1:1234/v1 --model LOCAL_MODEL
research.cmd start research/sessions/example.json
research.cmd review SESSION_DIRECTORY
research.cmd stop SESSION_DIRECTORY
research.cmd resume SESSION_DIRECTORY
```

Use the printed folder. Review each checkpoint before resuming. Set approvals to an array of preview forms matching the steps in order for controlled runs. Set checkpoint_every to 1 for per-step review. The seed controls Ollama sampling only. Specify mathematical seeds in arguments. Token, turn and elapsed budgets are cooperative. A running HTTP or mathematical call can finish after cancellation. State includes tool results separately from model interpretations. Verify all interpretations, comparisons, uncertainty and proposed follow-ups before use.

If commands cannot be found use the virtual environment's absolute executable paths. Check model names against ollama list. A confirmation error means that the proposed JSON differs or approval is missing. Inspect the log before changing anything. Never put credentials in prompts or publish local logs.
