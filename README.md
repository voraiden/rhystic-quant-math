<div align="center">

<img alt="Rhystic Math. Mathematics. Markets. Intelligence." src="assets/brand/hero.svg" width="100%">

[![Tests](https://github.com/voraiden/rhystic-quant-math/actions/workflows/tests.yml/badge.svg)](https://github.com/voraiden/rhystic-quant-math/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-15294A?style=flat-square)
[![License](https://img.shields.io/badge/license-Proprietary-15294A?style=flat-square)](LICENSE)

[Mission](#mission) · [Divisions](#research-divisions) · [Install](#installation) · [Examples](#worked-examples) · [AI](#ai-integration) · [Verification](#verification) · [Attribution](#license-and-attribution)

</div>

[Derivatives reference API v1](docs/derivatives-v1.md) | [Integration contracts and synthetic fixtures](integrations/v1/README.md)

**Development snapshot.** Public source with proprietary terms. Installation examples assume authorization. The recovered version number identifies the baseline only.

## Mission

To make quantitative finance mathematics inspectable: every method with its assumptions stated, its numbers reproducible and its limits named. Rhystic Math is part of the Rhystic initiative, established 2026. It is an educational research library, not a source of trading advice.

**Where the project stands.** 152 implementations and most explanations come from an upstream MIT project. Rhystic has added 35 native methods, an audit that corrected inherited defects, metadata, AI safety checks and draft studies, all produced with AI assistance and **none reviewed by a person**. It has **no original mathematical research yet**. The [contribution records](docs/contributions.md) track this as it changes.

## Maintainer

I'm Aiden Yeung, a student developer based in New York with an interest in mathematics, quantitative finance, and artificial intelligence.

I created Rhystic to explore the intersection of mathematical theory and computational decision-making. My goal is to understand not only whether a quantitative model works, but why it works, under what assumptions it remains valid, and where it ultimately fails.

Rhystic Math is an extension of existing quantitative finance research, developed through mathematical study, computational experimentation, and rigorous statistical validation.

This project is an ongoing learning initiative. Its purpose is not to promise financial returns, but to make quantitative research more accessible, reproducible, and intellectually transparent.

*Aiden Yeung, Founder & Maintainer ([@voraiden](https://github.com/voraiden))*

## Research divisions

[The research catalog](docs/research-api.md) maps these twelve domains to the same guarded implementations used by Python and the tool registry. The counts indicate available entry points. They do not certify complete domain coverage.

| Domain | Methods | Example |
|---|---:|---|
| Numerical Mathematics | 11 | `condition_number` |
| Probability and Statistical Inference | 26 | `holm_adjust` |
| Financial Time Series and Econometrics | 32 | `newey_west_se` |
| Stochastic Processes and Simulation | 20 | `simulate_gbm` |
| Quantitative Signal Research | 4 | `rank_ic` |
| Factor Models and Covariance Estimation | 14 | `ledoit_wolf_covariance` |
| Portfolio Construction and Optimization | 5 | `constrained_rebalance` |
| Risk Mathematics | 15 | `historical_expected_shortfall` |
| Derivatives and Financial Engineering | 18 | `implied_vol` |
| Market Microstructure and Execution Mathematics | 14 | `implementation_shortfall` |
| Statistical Learning and Financial ML | 6 | `brier_score` |
| Research Validation and Performance Analysis | 22 | `point_in_time_split` |

### Compatible Python modules

| | Module | Scope |
|:-:|---|---|
| I | [Foundations](docs/divisions/01-foundations.md) | Probability, expectation, sampling error |
| II | [Mathematical Methods](docs/divisions/02-mathematical-methods.md) | Linear algebra, calculus, optimisation |
| III | [Financial Econometrics](docs/divisions/03-financial-econometrics.md) | Regression, stationarity, cointegration, GARCH |
| IV | [Stochastic Systems](docs/divisions/04-stochastic-systems.md) | Random walks, Brownian motion, Itô calculus |
| V | [Asset Pricing](docs/divisions/05-asset-pricing.md) | Option pricing, Greeks, factor models |
| VI | [Portfolio Science](docs/divisions/06-portfolio-science.md) | Allocation, covariance estimation, sizing |
| VII | [Risk Analytics](docs/divisions/07-risk-analytics.md) | Value at risk, expected shortfall, drawdown |
| VIII | [Market Dynamics](docs/divisions/08-market-dynamics.md) | Microstructure, impact, execution |
| IX | [Computational Intelligence](docs/divisions/09-computational-intelligence.md) | Classification metrics, hidden Markov models |
| X | [Research Methodology](docs/divisions/10-research-methodology.md) | Multiple testing, walk-forward, deflation |

## Library capabilities

<img alt="Architecture: Python, command line, MCP and compatibility interfaces over ten divisions and one set of implementations" src="assets/brand/diagrams/architecture.svg" width="100%">

- **187 functions** across twelve research domains and ten compatible modules, on NumPy and SciPy only.
- **A strategy check** (`rhystic-check`) that asks whether a return series survives significance, selection-bias and drawdown tests.
- **AI interfaces** (MCP, local REST, local models, tool schemas), so a model can call the functions instead of estimating numbers.
- **A [formula reference](docs/formula-reference.md)** of 50 results with notes in each division.
- **[Metadata for every function](integrations/schemas/registry.json)**: formula, units, domain, assumptions, failure cases, references.

| Status | What |
|---|---|
| Available | The library, `rhystic-check`, MCP, REST, the guarded local agent |
| Experimental | [Research sessions](docs/ai-integration/research-sessions.md), [draft studies](research/README.md) |
| Planned | Human review, original investigations, the [roadmap](DEVELOPMENT_ROADMAP.md) candidates |

## Installation

```bash
pip install git+https://github.com/voraiden/rhystic-quant-math
```

```python
import rhystic_math as rm

rm.black_scholes_call(S=100, K=100, r=0.05, sigma=0.2, T=1)   # 10.45
rm.risk_analytics.parametric_var(sigma=0.02, value=1_000_000)  # 32897, one-day 95%
```

Older code using `qtmath` still works. See [installation](docs/installation.md) and the [first tutorial](docs/tutorials/getting-started.md).

## Worked examples

Written for Rhystic Math (AI-assisted). Each runs as is and uses synthetic or closed-form inputs.

### The best of 100 worthless strategies

[`examples/selection_bias.py`](examples/selection_bias.py) generates 100 series of pure noise, two years each, and keeps the winner.

| Result (seed 2026) | Value |
|---|---|
| Annualised Sharpe of the best | 1.64 |
| Its t-statistic, if you forget the other 99 | 2.32 |
| Chance that 100 tests at 5% produce a false winner | 99.4% |

The winner looks significant. It is noise by construction.

### Where the volatility-drag shortcut bends

[`examples/volatility_drag.py`](examples/volatility_drag.py) compares g ≈ μ − σ²/2 with the exact growth of returns alternating between μ + σ and μ − σ, with μ = 10%.

| σ | Shortcut | Exact |
|---|---|---|
| 5% | 9.88% | 9.43% |
| 20% | 8.00% | 7.85% |
| 40% | 2.00% | 2.44% |

The shortcut drops higher-order terms, and even its sign of error changes with σ.

### One strategy, two verdicts

```bash
rhystic-check examples/synthetic_returns.csv              # one idea tried
rhystic-check examples/synthetic_returns.csv --trials 50  # best of 50
```

The same series (Sharpe 1.18, synthetic) is rated *promising but unproven* as a single trial and *no evidence of edge* as the best of 50.

## AI integration

Works with any model, offline, with no API key. Connect in one of these ways:

```bash
# Local model through Ollama
rhystic-ai --provider ollama --model qwen3.5:9b

# MCP clients such as Claude Code and Codex
claude mcp add rhystic-math -- rhystic-mcp
codex mcp add rhystic-math -- rhystic-mcp

# Local REST API with OpenAPI
rhystic-ai --serve
```

On Windows: run `.\integrations\ollama\setup.ps1`, then `.\integrations\ollama\rhystic-ai.ps1 -Model NAME`.

[Full guide](docs/ai-integration/README.md) · [What has been tested](AI_COMPATIBILITY.md) · [llms.txt](llms.txt)

<img alt="MCP, REST, local models and Python agents share one validation layer and one implementation" src="assets/brand/diagrams/ai-integration.svg" width="100%">

## Verification

<img alt="Research pipeline: question, derivation, implementation, verification, experiment, record" src="assets/brand/diagrams/research-pipeline.svg" width="100%">

A passing test shows that code matches the values written in the test. It does not show a model is right. [Verification levels](docs/verification.md) keep the two apart.

| Claim | Level |
|---|---|
| 187 functions agree with an independent method on the tested inputs, 63 of them after a correction | Independently verified on those inputs (AI-run); [audit registry](docs/audit-registry.md) |
| Black-Scholes call and put prices agree with direct numerical integration on 360 cases | [Independently verified](benchmarks/black-scholes-verification.md) (AI-run) |
| Any function, derivation or study | **Not** human-reviewed |

<img alt="Selected functions that cross-check or build on one another" src="assets/brand/diagrams/function-relationships.svg" width="100%">

## Research

<img alt="Library, draft studies and model sessions, with review by a person before anything moves into the library" src="assets/brand/diagrams/research-lab.svg" width="100%">

Six draft studies on synthetic data, each with its script, seed and limitations:

| Study | One result |
|---|---|
| [Pricing convergence](research/studies/001-option-pricing-convergence/README.md) | Tree error shrinks at first order but oscillates |
| [Sharpe significance](research/studies/002-sharpe-significance/README.md) | The best of 100 skill-free strategies passed PSR 99.8% of the time |
| [Portfolio robustness](research/studies/003-portfolio-robustness/README.md) | With 30 observations of 20 assets, sample minimum variance was worse than equal weight |
| [Volatility estimation](research/studies/004-volatility-estimation/README.md) | Range estimators are efficient but biased low |
| [Selection power](research/studies/005-selection-power/README.md) | At 100 independent trials the 0.95 DSR rule detected 3.75% of alternatives in the Gaussian model |
| [Signal decay](research/studies/006-signal-decay/README.md) | The simulated signal was indistinguishable from zero at delay eight |

<img alt="Portfolio volatility and weight stability by estimation window for four allocation rules, synthetic data" src="research/studies/003-portfolio-robustness/robustness.png" width="100%">

## Roadmap

The audit is done once by AI and needs human review. See the [development roadmap](DEVELOPMENT_ROADMAP.md) and [open questions](research/open-questions.md).

## Contribution records

[docs/contributions.md](docs/contributions.md) separates inherited implementations, new Rhystic implementations, AI assistance, the maintainer's own mathematical investigations (none recorded yet), verified results and open questions.

## Documentation

[Documentation index](docs/README.md) · [Audit registry](docs/audit-registry.md) · [Learning guide](docs/learning-guide.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Brand guidelines](BRAND_GUIDELINES.md) · [Research](research/README.md) · [Publications](publications/README.md)

## License and attribution

Aiden Yeung reserves rights to original proprietary work. See [license terms](LICENSE) and [source provenance](PROVENANCE.md). Rhystic Math builds on [quant-trading-math](https://github.com/51bodila/quant-trading-math) by @51bodila, whose copyright notice is preserved; see [ATTRIBUTION.md](ATTRIBUTION.md). The Rhystic emblem and wordmark are [not covered by the MIT License](assets/brand/NOTICE.md).

Educational material, not financial advice. Trading involves risk of loss.
See the [twelve research divisions and integration conventions](docs/research-api.md) for the v1 catalog.
The [historical Treasury bill experiment](research/studies/007-bill-forecasts/README.md) found no evidence that an expanding AR(1) forecast improved on carrying the last rate forward over the 40 reserved quarters.
Run the [six synthetic workflows](research/studies/008-workflows/README.md) to study spread trading, attribution, volatility, constrained allocation, delta hedging and execution costs.
The [notebooks](notebooks/README.md) replay historical forecast errors and synthetic signal, cost and hedge diagnostics.
