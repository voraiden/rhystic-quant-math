# Orders M001 to M006

2026-12-31. Work by Claude (Sonnet 5.6, after earlier sessions on Opus 5.6) under the maintainer's order.
Nothing here has been reviewed by a person.

## M000, final verification
| Check | Result |
|---|---|
| Repository public, history and MIT license intact | Yes |
| Fork detachment | **Not completed.** GitHub still reports `isFork: true` |
| Social preview | Custom image set |
| GitHub Actions | Manual runs enabled; first run failed on Python 3.13 (MCP parameter descriptions lost); fixed |
| Clean install from GitHub | `rhystic_math` and `qtmath` import; `rhystic-check`, `rhystic-mcp`, `rhystic-ai`, `qtmath-check` run |
| Branding outside MIT | Documented in `assets/brand/NOTICE.md`; emblem and palette unchanged |

## Audit (M001) and metadata (M002)
- 184 functions in the [audit registry](../audit-registry.md): 128 agree with a reference on the tested inputs,
  56 were corrected and then agree. 0 are left under review. None is human-reviewed.
- "Agrees with a reference" covers the inputs in `tests/test_reference.py`, not the whole domain. References
  range from independent libraries to hand-derived identities; the registry names which for each function.
- Defects included: variance returning 0 for large values, an impossible Bayes input accepted, a constant
  series with a Sharpe of 6e15, a saddle point returned as a minimum, portfolio weights of 1e13 for a singular
  covariance, implied volatility of 0.30 where the true value was 0.05.
- Every function has formula, units, domain, assumptions, failure cases, references and complexity in one
  registry. References are cited from the standard literature and were **not** checked against the texts.
  Worked examples are the docstring examples where they exist.
- Not met: derivations are cited, not written out. Numerical tolerances are not recorded per function.

## Safety (M003)
[What is checked](../ai-integration/safety.md) and [live runs](M003-adversarial-runs.md). In one injection
case the local model did turn -0.3 into 0.3; the guard blocked it.

## New implementations (M004)
32 established methods in `rhystic_math/native/`, none novel. Remaining candidates are in the
[roadmap](../../DEVELOPMENT_ROADMAP.md).

## Studies (M005)
Four [draft studies](../../research/README.md) with synthetic data and fixed seeds. No notebooks or written
derivations were produced.

## Research assistant (M006)
[`rhystic-research`](../ai-integration/research-sessions.md): tested with a fake server and one short two-step
live session. No long GPU workload was run.

## Recommended next steps
1. Review the audit corrections yourself, starting with `tests/test_corrections.py`.
2. Work through the [learning guide](../learning-guide.md) and record one derivation of your own.
3. Ask GitHub Support, or use the repository's "Leave fork network" setting, if you still want detachment.
4. Have someone check the cited references against the books and papers.
