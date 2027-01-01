# AI compatibility

Last updated 2026-12-31. "Tested" means it was actually run; anything else is expected to work from the interface standard and may not.

## Tested

| Integration | What was run |
|---|---|
| Ollama 0.40.26 with `qwen3.5:9b`, native tool calling | Live questions on an RTX 4070: pricing, sizing, VaR and shortfall, invalid input |
| Same model, `--mode text` | One live question |
| `--provider openai` against Ollama's OpenAI-compatible endpoint | Live question |
| MCP server, full and `--discovery`, with the official MCP Python SDK 2.4.1 client | Initialise, list tools, call |
| REST API, Python SDK, CLI | Automated tests, including consistency with MCP |
| `setup.ps1` and `rhystic-ai.ps1` on Windows PowerShell 5.1 | Setup, then one live question |

Live runs show the path works, not that a model will always choose correctly.

## Not tested

| Environment | Route | Note |
|---|---|---|
| Claude Code, Claude Desktop | MCP | Configuration provided |
| Codex, Cursor, Gemini CLI, OpenCode | MCP | Configuration provided |
| LM Studio | MCP or `--provider openai` | |
| Open WebUI | OpenAPI tool server | Docker installs need extra networking |
| Other cloud agents | Tool definitions | |

## Not directly supported
ChatGPT and the Gemini app: hosted connectors need a public server, which this project does not provide. Use [plain text](docs/ai-integration/plain-text.md).
