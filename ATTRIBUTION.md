# Attribution and provenance

## Upstream foundation
Rhystic Math is derived from [quant-trading-math](https://github.com/51bodila/quant-trading-math) by [@51bodila](https://github.com/51bodila), MIT License. The upstream copyright and permission notice is in [LICENSE](LICENSE), and the upstream Git history is preserved in a separate archive.

Baseline commit `19e52378e8ac499bd833d51c35bb6efbadf4315c` (2026-12-10, version 1.2.0). Three of its five commits carry a `Co-Authored-By: Claude` trailer.

## What is inherited

| Now at | Upstream origin |
|---|---|
| `rhystic_math/_inherited/` | The ten level modules, moved, then corrected where the audit found defects |
| `rhystic_math/_inherited/check.py`, `rhystic_math/mcp_server.py` | Moved and adapted: names, grouping, command handling, validation |
| `tests/test_level*.py`, `test_check.py`, `test_mcp_server.py` | Upstream tests (one server-name assertion changed) |
| Formula notes in `docs/divisions/` | The level notes, regrouped and relabelled |
| `data/formulas.*` | Regrouped formula data |
| `examples/synthetic_returns.csv` | Unchanged |
| `skills/rhystic-math/` | Adapted agent skill |

## What Rhystic added
The division architecture, `rhystic_math` package interface, the implementations of established methods in `rhystic_math/native/`, the metadata registry, corrections to inherited code (listed in [docs/audit-registry.md](docs/audit-registry.md)), compatibility aliases, new tests and examples, the Black-Scholes verification, documentation, graphics and tooling. See [docs/contributions.md](docs/contributions.md).

## AI assistance
Early Rhystic additions through M006 were produced by Anthropic's Claude (Opus 5.6 and Sonnet 5.6, via Claude Code) under the maintainer's direction. The maintainer supplied the README's maintainer note, the brand specification and the emblem file. AI-generated work is not presented as human-authored research. The copyright notice for Rhystic contributions does not imply that AI-generated material is necessarily protected by copyright; that depends on jurisdiction and human authorship.

## Not covered by MIT
The Rhystic emblem and wordmark: see [assets/brand/NOTICE.md](assets/brand/NOTICE.md).

## Fonts
Graphics contain outlines of Inter and JetBrains Mono, both under the SIL Open Font License 1.1.
