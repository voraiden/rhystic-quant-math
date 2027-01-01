# 001. Option pricing convergence

**Status: draft study.** Produced with AI assistance (Claude), not reviewed by a person, not peer reviewed.

**Data: synthetic.** Every number below comes from the simulation in [run.py](run.py); no market data is used.

## Question
How fast do a Cox-Ross-Rubinstein tree and Monte Carlo approach the Black-Scholes price?

## Hypothesis (stated before the run)
Tree error falls about as 1/steps (with oscillation); Monte Carlo RMSE about as 1/sqrt(paths); antithetic sampling lowers the constant, not the rate.

## Assumptions
- European call, S=100, K=105, r=4%, volatility 25%, one year, no dividends.
- Black-Scholes is the reference: all three methods share one model, so this tests numerics only.

## Methodology
Tree with 25 to 3200 steps. Monte Carlo with 50 seeds per path count, reporting root mean square error. Slopes are least-squares fits on log-log axes.

Random seed: 1.

## Results
Black-Scholes price: 9.556256

| Steps | Error | Steps x error | Run time (ms) |
|---|---|---|---|
| 25 | -0.095866 | -2.397 | 0.1 |
| 50 | +0.032288 | +1.614 | 0.1 |
| 100 | -0.021716 | -2.172 | 0.3 |
| 200 | +0.010185 | +2.037 | 0.6 |
| 400 | -0.004318 | -1.727 | 1.0 |
| 800 | +0.001228 | +0.982 | 2.5 |
| 1600 | -0.000566 | -0.906 | 5.8 |
| 3200 | +0.000724 | +2.316 | 13.4 |

| Paths | RMSE plain | RMSE antithetic | Variance ratio |
|---|---|---|---|
| 1000 | 0.53703 | 0.38483 | 1.95 |
| 4000 | 0.27387 | 0.19999 | 1.88 |
| 16000 | 0.11457 | 0.09692 | 1.40 |
| 64000 | 0.06333 | 0.06025 | 1.10 |
| 256000 | 0.03180 | 0.02760 | 1.33 |

| Method | Fitted slope |
|---|---|
| binomial | -1.10 |
| monte_carlo_plain | -0.51 |
| monte_carlo_antithetic | -0.47 |

![convergence](convergence.png)

## Findings
- The tree error changes sign from one step count to the next and steps x error stays within about 2.4 in size, so convergence is first order but not monotone (fitted slope -1.10). 3200 steps gave a larger error than 1600.
- Monte Carlo slopes were -0.51 plain and -0.47 antithetic, consistent with 1/sqrt(paths).
- Antithetic sampling lowered RMSE at every path count, by a variance ratio between 1.1 and 2.0. The spread of that ratio is mostly noise from using 50 seeds.
- For this one-dimensional European option the tree reached errors near 0.001 within milliseconds, while Monte Carlo RMSE was still about 0.03 at 256000 paths. That says nothing about path-dependent or high-dimensional payoffs.

## Limitations
- Run times vary between runs.
- One contract. Rates of convergence are typical, constants are not.
- Run times are from one machine and one run.
- Antithetic RMSE compares equal path counts, not equal run time.

## Reproduce
```powershell
pip install -e ".[dev,research]"
python research/studies/001-option-pricing-convergence/run.py
```
Software: rhystic_math 1.4.0, python 3.12.10, numpy 2.6.0, scipy 1.18.1, matplotlib 3.11.2 (win32).
