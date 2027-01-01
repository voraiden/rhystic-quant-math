# RM-001 continuation

Owner and maintainer Aiden Yeung. Active repository [voraiden/rhystic-quant-math](https://github.com/voraiden/rhystic-quant-math). Independent public source, proprietary original work and preserved prior grants. Keep the original fork intact. No remote deletion without specific owner confirmation, no paid overage or trading. Unattended sessions make local commits only.

## Current checkpoint

Verified a4b0b8d on Windows with 891 tests. See docs/smile.md and docs/exercise.md. The structured API is 1.2.0, kept separate from the package's 1.4.x compatibility version. Exact pins still required. A flat SABR fit was initially reported stable. Relative column scaling detects the unidentified direction. Corrected the Heston comparison argument order in the independent test. All changes and tests recorded. Remaining work includes off-grid event dates, American sensitivities and downstream integration tests. Keep CPU-only and do not start any model. Disable unattended resume until specifically reauthorized.

## Prior checkpoint

RD-002M.1 / RD-002M.2. Verified c4bae4b locally on Windows with 859 tests. Includes 8b11f9d bridge and separate structured derivatives API v1. See docs/derivatives-v1.md. Calendar checks are discrete and restricted to one forward. No execution or empirical validation. Failed migration check revealed missing supplemental registry and an encoding error in README was fixed before the full replay. The next guard-message change passed nine targeted tail tests. Rerun the full suite before publication.

Remaining objectives include independent early-exercise benchmarks, expanded term structure data, a point-in-time research handoff and downstream integration. Keep research private. The scheduled continuation task remains disabled. No autonomous restart without owner approval. No paid usage.

## Historical RM checkpoint

RM-001D consolidation with initial expansion. Latest locally verified implementation 47c5784. Windows Python 3.12.10 passed 789 tests in 53.37 seconds including all reference tests. The last confirmed remote build before this checkpoint was [47c5784](https://github.com/voraiden/rhystic-quant-math/actions/runs/53081779215). Check the current commit and CI before any release. No release yet.

187 methods, 185 JSON tools, 124 reference agreements and 63 corrected entries on selected inputs. See docs/methods.csv and docs/audit-registry.md. New capabilities include variable-time validation, delayed rank IC and capped cost-aware allocation. The latest four-cost synthetic example matched analytical tilts. Results show mathematical behavior only.

Isolated wheel installation passed scripts/check_wheel.py and pip check. Initial installation inherited a source PYTHONPATH and pip skipped the distribution. Use python -I -m pip install dist/<wheel> in a clean environment, then python -I scripts/check_wheel.py. The CI job now performs these checks. The latest synthetic study includes a negative control and an inconclusive delay-eight result.

Two executable notebooks replay studies 006 through 008. Six notebook and study tests passed. See notebooks/README.md. Historical forecast protocol 5ea2e6d produced no evidence of improvement. Synthetic allocation and execution checks are in study 008.

The six workload measurements in benchmarks/workloads-windows.json use fixed seed 148. The first run failed in the benchmark comparison because it subtracted two Python lists. Converting the IC vector to an array fixed the comparison. See research/reference-pins.csv for 13 GitHub source snapshots and four unclassified licenses. No external code was incorporated from these lookups.

## Next work

1. Read AGENTS.md, docs/math-standards.md, PROVENANCE.md, RECOVERY_MANIFEST.md and the source ledger. Run git status and git log -5. Preserve any unfinished work. No repeated recovery.
2. Complete the evidence audit by division and document assumptions, domain failures, units, numerical precision and remaining reference gaps. Covariance scaling and target defects were addressed in 1c29614. Next audit statistical power, extreme-value risks and inference under dependence.
3. Extend study 006 with point-in-time universe controls and uncertainty for paired differences across delays. Compare against simple baselines. Review study 008 transaction costs and the six completed synthetic cases. The final 40 quarters of study 007 have been seen. Do not reuse them for tuning. Address remaining methods in all twelve divisions. Keep historical results separate from synthetic experiments.
4. Resolve missing source verification and licensing in research/sources.csv. Remaining work includes further empirical reproduction, website reconstruction, benchmarking and distribution review. Keep the old repository, retain upstream notices and avoid release claims.
5. From the repository root use the installed editable environment. On Windows run .venv/Scripts/python.exe scripts/generate_docs.py then .venv/Scripts/python.exe -m pytest -q and .venv/Scripts/python.exe scripts/publication_check.py --history. Review the diff, record failures as well as successes and commit a checkpoint. For a fresh checkout install with python -m pip install -e ".[dev]".

## Historical run log

A recovered. B initial audit recorded in PROVENANCE.md. 682 tests passed on Windows Python 3.12 with checkout on PYTHONPATH. Four example imports failed on the old main in its moved environment. At that checkpoint the next step was to verify clean packaging and establish twelve division mapping. Preserve old fork. No deletion without approval. No paid usage, credentials for trading, live orders or unapproved release.
RM-001C. Root d3f3cba passed all five Actions jobs (53078075210) and isolated Windows Python 3.12 installation. New catalog partition test passed. At that checkpoint the next step was to reproduce and fix extreme-scale portfolio diagnostics, then audit inherited math.
RM-001D cycle 1. From df2d2b0, fixed portfolio scale failures. 694 passed. See docs/reports/scale.md for the failed independent solver and revised reference. At that checkpoint the next step was to fix adjacent price cancellation with decimal reference checks.
RM-001D cycle 2. Previous verified commit 0f08c6a. Fixed simple and log returns and rejected price matrices. 703 Windows tests passed. 126 reference agreements and 58 corrections. Two source retrieval failures recorded in research/sources.csv. At that checkpoint the next step was to audit probability tails and timestamp leakage. Run .venv/Scripts/python.exe -m pytest -q with repository on PYTHONPATH and regenerate docs before committing.
RM-001D cycle 3. Previous verified commit 9022ad7. Stabilized rare-event mutual information and Jensen-Shannon divergence. 68 precision and reference tests passed. Initial midpoint and unscaled summation both failed the smallest subnormal test. At that checkpoint the next step was to verify selection bias under large trial counts.
RM-001D cycle 4. Last verified 97e462a. Corrected expected maximum Sharpe tail quantiles, 59 targeted tests passed. At that checkpoint the next step was to execute the prespecified selection power study and report all cells.
Study 005 executed from design 51051b5. All 18 estimates passed simulation checks. DSR detection was only 3.75 percent at 100 trials in this synthetic model. At that checkpoint the next step was to run the complete suite and investigate point-in-time validation.
RM-001D. Selection study commit 1c7cacf passed 720 tests. Point-in-time validation now handles variable delays and panel rows, including independent TimeSeriesSplit comparison. Windows 734 passed. At that checkpoint the next step was to evaluate remaining conditional risk diagnostics and data contracts.
RM-001D. Previous verified 21601aa. Risk change passed 10 targeted tests. See benchmarks/historical-risk-windows.json. At that checkpoint the next step was to audit portfolio constraints and inference assumptions.
RM-001D. From 8ab0f55, corrected two unit-budget failures. 111 targeted tests passed. See docs/reports/scale.md. At that checkpoint the next step was to full regression and coverage assessment.
At 7f6cb29 the budget fixes passed 749 tests. First cost-aware allocation integration passed 763 tests. Synthetic cost example reproduced the four analytical tilts. Updated generated evidence after testing. Rerun tests and verify CI.
Rank IC passed independent HAC and Spearman checks and prefix stability tests. Next execute study 006 from the committed design, reporting all eight comparisons.
Study 006 completed with design edfcdd4. Every control interval included zero, as did the longest signal delay. No market data or profitability inference.
At c06566d GitHub Actions run 53080883948 passed including isolated wheel verification. PCA trace, correlation and fourth-moment defects reproduced. See tests/test_covariance_scale.py and benchmarks/README.md. Next verify the scaled path and run a historical forecasting comparison.
Study 007 protocol committed before scoring. Do not tune on the reserved final 40 quarters.
Study 007 complete. 40 held-out quarterly observations are now spent. MAE difference 0.04699 with interval [-0.03898,0.13296]. No improvement supported. Do not tune and retest on these quarters.
At cf428bf all 781 tests passed. GARCH forecasts returned zero instead of 1e-18 on the first step. Stable geometric sum and explicit first step passed 40 targeted tests. Always supply init_var from pre-evaluation observations for forecasting.
Study 008 protocol fixed before running six synthetic workflows. Implement and report all cells, keeping explanatory factors apart from forecasts.
Study 008 executed from design e5fc738. All six workflows recorded. High costs eliminated the simulated spread gain. Variance comparison inconclusive. See study README and results.json.
All four new study replay tests passed locally. Confirm the cross-platform runs and package checks.
RD-002M.1 supersedes earlier continuation. Watchdog disabled, no automatic restarts authorized. 187 distinct legacy division callables at 0a23311. M1 IN_PROGRESS. Engine pins historical dd43614. 16 schema fixtures and 23 numerical bridge cases passed 48 checks. No Engine changes. Next futures and forward options. Research is isolated in the sibling private subsystem.
Verified df7f98c on Windows with 870 tests. See docs/exercise.md. Earlier bridge and derivative v1 passed public Actions run 53111358785 for 1912a3e. Next compare Heston, jump risk and smile calibration to independent references. No automatic restart.
