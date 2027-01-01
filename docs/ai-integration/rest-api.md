# Local REST API

```bash
rhystic-ai --serve --port 8765
curl "http://127.0.0.1:8765/functions?q=kelly"
curl -H "Content-Type: application/json" -d '{"p": 0.55}' http://127.0.0.1:8765/functions/kelly_bet_fraction
```

In Windows PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:8765/functions/kelly_bet_fraction -Method Post -ContentType application/json -Body '{"p": 0.55}'
```

| Route | Purpose |
|---|---|
| `GET /openapi.json` | One operation per function |
| `GET /openapi-discovery.json` | Search, describe, call |
| `GET /divisions`, `GET /functions?q=` | Discovery |
| `GET /functions/{name}` | Description and schema |
| `POST /functions/{name}` | Run with a JSON object |

The server listens on 127.0.0.1, rejects other `Host` headers, requires `Content-Type: application/json` and has no authentication. Any program on your machine can call it. Do not expose it.

## Open WebUI
Add the server as an OpenAPI tool server in the admin settings (untested). An Open WebUI running in Docker cannot reach the host's loopback address without extra networking that this project does not configure.
