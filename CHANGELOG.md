# Changelog

## Unreleased

Independent repository under voraiden/rhystic-quant-math. Existing releases and prior license grants remain historical. See LICENSE for proprietary terms and preserved notices.

- Twelve-domain catalog and three new methods for point-in-time data, constrained rebalancing and delayed signal diagnostics.
- Corrected cancellation and overflow in returns, tail statistics, portfolio allocation, information measures and extreme selection quantiles.
- Two new synthetic studies, installed wheel verification and reference benchmarks.
- Recovered validation boundary and host review controls. See RECOVERY_MANIFEST.md for the snapshot inventory.

## [1.4.0] - 2026-12-31

### Added
- 32 functions in `rhystic_math/native/` (established methods, AI-assisted), for 184 in total.
- Metadata registry (`rhystic_math/metadata/`): formula, units, domain, assumptions, failure cases, references and complexity for every function.
- [Mathematical audit registry](docs/audit-registry.md), independent reference tests and one regression test per corrected defect.
- `q` (dividend yield) on the put-call parity functions.

- Guarded local agent: blocks sign flips, untraceable values and post-error substitutions; audit records and `rhystic-ai --review` ([details](docs/ai-integration/safety.md)).

- Four draft studies on synthetic data in `research/studies/`.

- `rhystic-research`: bounded research sessions with checkpoints ([guide](docs/ai-integration/research-sessions.md)).

### Fixed
- Defects in inherited functions, listed per function in the audit registry. Several now raise `ValueError` where they returned a wrong or meaningless number.
- MCP parameter descriptions were lost on Python 3.13.
- `walk_forward_splits` could not be called through MCP or REST.

## [1.3.0] - 2026-12-31

### Added
- `rhystic_math` package with ten research divisions; `rhystic-check` and `rhystic-mcp` commands.
- Rhystic brand system, brand guidelines and plot style.
- Division documentation, formula reference, tutorial and MCP guide.
- Selection-bias and volatility-drag examples; Black-Scholes verification.
- Publication check, contribution records, research templates, expanded CI.

- Model-independent AI integration: `rhystic-ai` for local models, loopback REST API with OpenAPI, tool schemas, function registry, `llms.txt`.
- Validation and size limits on MCP, REST and agent calls; MCP `--discovery` mode.

### Changed
- Distribution renamed from `quant-trading-math` to `rhystic-math`.
- Implementations moved to `rhystic_math`; `qtmath` is now a set of aliases.
- MCP server name is `rhystic-math`; tool titles are grouped by division. Tool names are unchanged.
- Agent skill moved to `skills/rhystic-math/`; tutor prompt rewritten.
- README rewritten; formula data regrouped.

### Removed
- Upstream banners, formula sheet image and level folders (available in Git history).

## [1.2.0] - 2026-12-10
Upstream baseline, commit `19e5237`.
