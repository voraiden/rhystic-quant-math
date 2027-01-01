# RM-001A recovery

[File inventory](docs/recovered.csv) records all 225 input paths, their origins and pre-revision SHA-256 hashes. Each matched restored Git content or the archived working copy after newline normalization.

| Source | Condition and disposition |
|---|---|
| main and origin/main dd43614 | Clean. Retained 211 files including ten division interfaces, native and inherited methods, metadata, 50 formula notes, corrections, tests, examples, AI tools, assets and workflow |
| claude/math-research e802951 | Clean local commit. Added validation boundary, structured errors, tests and coordination notes |
| codex/platform-engineering and origin counterpart 7b2c943 | One disjoint commit. Integrated host review, session controls, schemas, REST, MCP and tests |
| Platform working tree | Modified ignore file plus untracked website builder, package manifest and lock. All 28 scenario tables ran. Missing HTML, JS, CSS and guide |
| upstream/main 19e5237 | Verified against remote. Attribution reference only |
| Ignored material | Preserved environments, local logs, baseline ZIP, build outputs, caches and node_modules in private archive only |
| Research | Four synthetic draft studies with scripts, charts and results, Black-Scholes integration benchmark. Notebook, derivation and publication directories held README files only |
| Orders | Resume files, roadmap, M001–M006 report, coordination and platform handoffs are historical records |

Repaired both moved worktrees after backup. No stashes or dangling objects in full fsck without reflogs. Fourteen distinct reflog tips. No edits to Rhystic - Previous.

Private backup Rhystic-Recovery-RM001/before.zip under owner profile has SHA-256 A634E3867098A5B81BC4CE3B5D91BF61B513B8C4C00FC33ED4112D03435687A7. Reread all 18,606 entries against verified.json. Extracted Git database passed fsck. Restore to an empty folder and repair both worktrees. Remote mirror remote.git passed fsck and a separate no-local clone restored both branches. Exported repository metadata, branches, labels and workflows. Issues, PRs, comments, releases, tags, milestones, hooks and child forks returned empty.

Old fork remains in place. Refresh backups and obtain explicit approval before deletion. Current token lacked delete_repo. New history initialized independently.
