# Branch `claude/math-research`: ownership and continuation

Common baseline with other work: `dd43614` (473 tests passed on a fresh environment, 2026-12-31).
Worktree: `.claude/worktrees/math-research`. Do not merge into `main` without the maintainer.

## Ownership
| Claude (this branch) | Codex |
|---|---|
| `rhystic_math/native/`, `_inherited/` (verified defects only), `errors.py`, `boundary.py`, `metadata/` | `rhystic_math/ai/` (except the shared files below), `mcp_server.py`, `rest` |
| `derivations/`, `research/`, `notebooks/`, `curriculum/` | website, laboratory, calculators, adapters |
| `tests/test_reference*.py`, `test_boundary.py`, `test_derivations.py`, `test_new_*.py` | integration tests, CI, packaging, release |

## Files that need coordination at merge time
- `rhystic_math/__init__.py` and the ten division modules: this branch adds exports and installs the boundary.
- `rhystic_math/ai/registry.py`: this branch adds fields to each record (additive only).
- `rhystic_math/ai/_verification.py`, `integrations/schemas/*`, `llms.txt`, `docs/audit-registry.md`,
  `docs/divisions/*`: **generated**. Never merge by hand; rerun `python scripts/generate_docs.py`.
- `pyproject.toml` (optional dependencies only), `README.md`, `CHANGELOG.md`, `RESUME.md`,
  `docs/contributions.md`.

## Interface contract for Codex
See [math-interface.md](math-interface.md).

## Continuation
See the end of this file; it is updated at each milestone.
