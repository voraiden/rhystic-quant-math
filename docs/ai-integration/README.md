# AI integration

![Any model, one set of functions](../../assets/brand/diagrams/ai-integration.svg)

Rhystic Math does not depend on any model or provider. Every interface calls the same functions. MCP, REST and agent calls are validated and size-limited; a direct Python import is not.

| Interface | Start it | Guide |
|---|---|---|
| Local model (Ollama, OpenAI-compatible) | `rhystic-ai --model NAME` | [Local models](local-models.md) |
| MCP | `rhystic-mcp` | [MCP clients](mcp-clients.md) |
| REST with OpenAPI | `rhystic-ai --serve` | [REST API](rest-api.md) |
| Tool definitions | `rhystic-ai --export openai` | [Custom agents](custom-agents.md) |
| Python | `import rhystic_math` (no added validation) | [Custom agents](custom-agents.md) |
| No tool calling | copy and paste | [Plain text](plain-text.md) |

## Discovery instead of 182 tools
Small models struggle with long tool lists. `rhystic-ai` always uses four tools: `search_functions`, `describe_function`, `call_function`, `list_divisions`. MCP and REST offer the same with `rhystic-mcp --discovery` and `/openapi-discovery.json`.

## What each function exposes
The [registry](../../integrations/schemas/registry.json) records name, definition, parameters, units convention, return type, references, examples and verification status, all derived from the code. Valid ranges, assumptions and limitations are filled only where the docstring states them; most are `null`. A `null` means undocumented, not unrestricted.

A new function added to a division module with a docstring appears in every interface automatically. Run `python scripts/generate_docs.py` to refresh the static files.

## Safety
- Only library functions can run. There is no code execution tool.
- Arguments are checked against the schema; size limits apply (100,000 values, counts up to 1,000,000, 5,000,000 simulation steps).
- There is no per-call time limit, so a maximal request can still be slow.
- Agent loops stop after `--max-steps` model turns.
- Services bind to this machine only by default.
- Results are educational and analytical. Nothing here places trades.

## Safety checks
[What is checked between a model and the mathematics](safety.md).

## Research sessions
[Bounded, reviewable sessions with a local model](research-sessions.md) (experimental).
