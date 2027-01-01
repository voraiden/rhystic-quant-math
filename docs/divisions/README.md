# Research divisions

| Division | Module |
|---|---|
| [I. Foundations](01-foundations.md) | `rhystic_math.foundations` |
| [II. Mathematical Methods](02-mathematical-methods.md) | `rhystic_math.mathematical_methods` |
| [III. Financial Econometrics](03-financial-econometrics.md) | `rhystic_math.financial_econometrics` |
| [IV. Stochastic Systems](04-stochastic-systems.md) | `rhystic_math.stochastic_systems` |
| [V. Asset Pricing](05-asset-pricing.md) | `rhystic_math.asset_pricing` |
| [VI. Portfolio Science](06-portfolio-science.md) | `rhystic_math.portfolio_science` |
| [VII. Risk Analytics](07-risk-analytics.md) | `rhystic_math.risk_analytics` |
| [VIII. Market Dynamics](08-market-dynamics.md) | `rhystic_math.market_dynamics` |
| [IX. Computational Intelligence](09-computational-intelligence.md) | `rhystic_math.computational_intelligence` |
| [X. Research Methodology](10-research-methodology.md) | `rhystic_math.research_methodology` |

## Adding mathematics
A division is a module today. When one grows, turn it into a subpackage with the same name and re-export from its `__init__.py`, so imports keep working. New Rhystic implementations go in the division itself, never in `_inherited/`, and follow the [standards](../math-standards.md).
