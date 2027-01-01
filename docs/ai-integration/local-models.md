# Local models

## Ollama on Windows

```powershell
git clone https://github.com/voraiden/rhystic-quant-math
cd rhystic-quant-math
.\integrations\ollama\setup.ps1
.\integrations\ollama\rhystic-ai.ps1 -Model qwen3.5:9b
```

On any system with the package installed:

```bash
rhystic-ai --provider ollama --model MODEL_NAME
rhystic-ai --model qwen3.5:9b --prompt "Kelly fraction for p=0.55 at even odds?"
```

The model must already be installed (`ollama list`). Nothing is downloaded or retrained.

## Options

| Option | Default | Use |
|---|---|---|
| `--mode auto\|native\|text` | auto | `text` for models that do not report tool calling |
| `--num-ctx` | 8192 | Lower if GPU memory is short |
| `--max-steps` | 8 | Bound on model turns per question |
| `--timeout` | 180 | Seconds per model request |
| `--think` | off | Let reasoning models think |
| `--log-dir`, `--no-log` | `~/.rhystic-math/logs` | JSON-lines record of questions, calls and answers |

Logs contain your questions. They stay on your machine.

Options are sent per request; your Ollama configuration is not modified.

## Measured on the maintainer's machine
`qwen3.5:9b` (Q4_K_M), Ollama 0.40.26, RTX 4070 12 GB, context 8192: loaded fully on the GPU; two single-function questions took about 13 s and 7 s.

## LM Studio and other OpenAI-compatible servers

```bash
rhystic-ai --provider openai --model MODEL_NAME --url http://127.0.0.1:1234/v1
```

A server that needs a token reads it from `RHYSTIC_AI_API_KEY`. A non-local URL is refused unless you pass `--allow-remote`.

## Limits
A model can pick the wrong function, misread a result or explain it badly. Check the printed function calls. In testing, one run of Qwen replaced an invalid negative volatility with a positive one; the instructions now forbid this, but instructions are not a guarantee.
