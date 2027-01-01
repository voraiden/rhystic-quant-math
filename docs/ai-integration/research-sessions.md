# Bounded research sessions

`rhystic-research` runs a list of questions, written by you, through a local model with fixed limits.
It is experimental. Its output is **unverified** and stays outside the library.

## Run it (Windows)
Start Ollama, then from the repository folder:
```powershell
.\scripts\research.ps1 start research\sessions\example.json
```
The command prints the session folder, under `%USERPROFILE%\.rhystic-math\research`. To control it:
```powershell
.\scripts\research.ps1 stop   <session folder>   # takes effect before the next step; Ctrl+C stops at once
.\scripts\research.ps1 review <session folder>   # read the report
.\scripts\research.ps1 resume <session folder>   # continue after reviewing a checkpoint
```

## Configuration
| Setting | Meaning | Default | Ceiling |
|---|---|---|---|
| `objective` | What the session is for; shown to the model | required | |
| `model` | Installed model name | required | |
| `steps` | Questions, run in order | required | `max_steps` |
| `allowed_functions` | The only functions that can run | required | |
| `max_steps` | Most questions | 8 | 20 |
| `max_turns_per_step` | Model turns per question | 6 | 10 |
| `max_total_turns` | Model turns per session | 30 | 100 |
| `max_seconds` | Total running time, across resumes | 600 | 3600 |
| `checkpoint_every` | Steps before it pauses for your review | 2 | 20 |

## What it cannot do
The model has four tools: search, describe, call, list. It has no shell, code execution, file access,
brokerage, credentials or way to change the library. Sessions only connect to a model server on this
machine. Nothing is scheduled; a session runs when you start it.

## What it records
`config.json` (the exact settings), `state.json` (model digest, package version, every call and answer),
`report.md`, and `logs/`. Temperature is 0, but local models are not guaranteed to repeat themselves.

The [safety checks](safety.md) apply, with their limits. A session can execute correct calls and still
explain them wrongly.
