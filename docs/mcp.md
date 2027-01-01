# MCP and AI integration

`rhystic-mcp` is a Model Context Protocol server over stdio with 182 tools, one per function that accepts JSON input. Its server name is `rhystic-math`. The server runs locally and needs no API key.

## Connect

| Client | How |
|---|---|
| Claude Code | `claude mcp add rhystic-math -- rhystic-mcp` |
| Codex CLI | `codex mcp add rhystic-math -- rhystic-mcp` |
| Claude Desktop, Cursor | Add the JSON below to the client's MCP configuration |

```json
{ "mcpServers": { "rhystic-math": { "command": "rhystic-mcp" } } }
```

If the command is not found, use `"command": "/path/to/python", "args": ["-m", "rhystic_math.mcp_server"]`.

An existing configuration that launches `qtmath-mcp` still works.

## Try it
"Price a one-year at-the-money call with spot 100, rate 5% and volatility 20%, then give its delta." The expected values are 10.45 and 0.637.

A tool returns the right arithmetic for the inputs it is given. Choosing the right model and inputs is still your job.

## Agent skill and tutor
- [`skills/rhystic-math/SKILL.md`](../skills/rhystic-math/SKILL.md) tells a coding agent how to use the library.
- [`data/tutor-prompt.txt`](../data/tutor-prompt.txt) sets up a chat model as a tutor.
