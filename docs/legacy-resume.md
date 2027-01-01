# Resume checkpoint

## Current order
M001 to M006, worked through on 2026-12-31. Report: `docs/reports/M001-M006-report.md`.

## Completed
M000 (except fork detachment), M000.1, M000.2, M001, M002, M003, M004 (32 functions), M005 (four drafts),
M006 (experimental).

## Implementation state
Version 1.4.0. 184 functions, 182 of them MCP tools. Audit registry: 128 agree with a reference, 56 corrected,
0 under review, 0 human-reviewed.

## Last verified commit
`7b942d2`: 473 tests passed locally; CI passed on Ubuntu 3.10, 3.12, 3.13 and Windows 3.12, plus the
publication check. Later commits only update this file.

## Outstanding mathematical issues
- Reference checks cover test inputs only. Derivations are cited, not written out.
- Cited references have not been checked against the texts.
- `sharpe_p_value` uses a normal approximation and is slightly lenient in short samples.
- Many direct Python calls still pass NaN through (the AI boundary rejects it).
- `expected_max_sharpe` is an approximation; the deflated Sharpe ratio's loss of power is unmeasured.
- `walk_forward_splits` purges but has no embargo. `coint_test` depends on regression direction.

## Next steps
1. Maintainer review of the corrections (`tests/test_corrections.py`).
2. Written derivations in `derivations/`, starting with Research Methodology.
3. Remaining candidates in `DEVELOPMENT_ROADMAP.md`.
4. Study of deflated Sharpe power.

## Blockers
- GitHub still lists the repository as a fork.

## Platform branch checkpoint
M009 and M009.1 added optional host approvals, adapter metadata, session controls, evaluation and setup guidance. Windows Python 3.12 passed 475 tests. See PLATFORM.md.
