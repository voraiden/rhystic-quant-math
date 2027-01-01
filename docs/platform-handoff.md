# Engineering handoff · dd43614

Claude owns divisions, mathematical inputs, metadata, validation, tests of theory, derivations and studies. Codex owns transports, sessions, site, packaging and integration tests on codex/platform-engineering. Coordinate changes here before integration. No changes to active research worktrees.

Keep division exports and metadata.get(name) aligned. ai.registry.registry() supplies catalog rows keyed by name. JSON tools are a subset, with inputSchema from mcp_server.build_tools. Add fields compatibly. Keep units identical to metadata.parameters.lookup. Flag missing units explicitly. Reference checks cover specific inputs only.

For site inclusion use research/studies/<slug>/README.md with adjacent results.json, run.py, PNGs and optional notebooks. Use derivations/<function>.md with dollar-delimited TeX. Include review status, prerequisites and references in the text. Report discrepancies with name, exact JSON, version, expected source and observed result here.

Integration requires verified tips on both branches and explicit maintainer approval.
