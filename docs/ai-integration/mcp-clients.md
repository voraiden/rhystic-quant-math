# MCP clients

Install first: `pip install git+https://github.com/voraiden/rhystic-quant-math`. Add `--discovery` to the command for four search-and-call tools instead of 184.

| Client | Setup |
|---|---|
| Claude Code | `claude mcp add rhystic-math -- rhystic-mcp` |
| Claude Desktop | Settings, Developer, Edit Config: merge [mcpServers.json](../../integrations/clients/mcpServers.json) |
| Codex | `codex mcp add rhystic-math -- rhystic-mcp` or [codex-config.toml](../../integrations/clients/codex-config.toml) |
| Cursor | Merge `mcpServers.json` into `~/.cursor/mcp.json` |
| Gemini CLI | Merge `mcpServers.json` into `~/.gemini/settings.json` |
| OpenCode | Merge [opencode.json](../../integrations/clients/opencode.json) |
| LM Studio | Merge `mcpServers.json` into its `mcp.json` |

If the command is not found, use the full path to Python with arguments `-m rhystic_math.mcp_server`.

These client configurations follow each client's format as understood at the time of writing and have **not** been tested in the clients. See [compatibility](../../AI_COMPATIBILITY.md).

## ChatGPT and the Gemini app
Their hosted connectors expect a server reachable over the internet. Rhystic Math is local by design and does not provide one. Use [plain text](plain-text.md) there.
