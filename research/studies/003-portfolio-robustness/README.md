# 003. Portfolio robustness under covariance estimation error

**Status: draft study.** Produced with AI assistance (Claude), not reviewed by a person, not peer reviewed.

**Data: synthetic.** Every number below comes from the simulation in [run.py](run.py); no market data is used.

## Question
Which allocation rules keep risk low and weights stable when covariance is estimated from data?

## Hypothesis (stated before the run)
Sample minimum variance is unstable and worst for short windows; shrinkage helps; equal weight and risk parity are stable but above the attainable minimum.

## Assumptions
- 20 assets, a stationary two-factor covariance that is known to the experiment only.
- Gaussian daily returns; no expected-return estimation; shorting allowed in minimum variance.

## Methodology
For each window, 200 repetitions: estimate weights from one sample and evaluate their volatility with the true covariance (the exact out-of-sample risk in this model). Turnover is the weight change when re-estimated on a second independent sample. Gross is the sum of absolute weights.

Random seed: 3.

## Results
Best attainable annualised volatility (true covariance): 14.05%. Equal-weight turnover is zero and is drawn at 0.001 on the log axis.

| Window | Method | True volatility | Gross | Effective assets | Turnover |
|---|---|---|---|---|---|
| 30 | equal weight | 16.24% | 1.00 | 20.0 | 0.00 |
| 30 | min variance (sample) | 24.38% | 3.55 | 12.8 | 4.57 |
| 30 | min variance (Ledoit-Wolf) | 16.06% | 1.50 | 13.7 | 1.46 |
| 30 | risk parity (sample) | 15.83% | 1.00 | 18.0 | 0.29 |
| 60 | equal weight | 16.24% | 1.00 | 20.0 | 0.00 |
| 60 | min variance (sample) | 17.04% | 2.13 | 12.9 | 2.22 |
| 60 | min variance (Ledoit-Wolf) | 15.49% | 1.53 | 13.5 | 1.34 |
| 60 | risk parity (sample) | 15.81% | 1.00 | 18.8 | 0.19 |
| 120 | equal weight | 16.24% | 1.00 | 20.0 | 0.00 |
| 120 | min variance (sample) | 15.29% | 1.75 | 13.1 | 1.42 |
| 120 | min variance (Ledoit-Wolf) | 14.95% | 1.53 | 13.4 | 1.15 |
| 120 | risk parity (sample) | 15.80% | 1.00 | 19.2 | 0.13 |
| 500 | equal weight | 16.24% | 1.00 | 20.0 | 0.00 |
| 500 | min variance (sample) | 14.33% | 1.55 | 13.7 | 0.64 |
| 500 | min variance (Ledoit-Wolf) | 14.31% | 1.51 | 13.7 | 0.61 |
| 500 | risk parity (sample) | 15.79% | 1.00 | 19.4 | 0.07 |

![robustness](robustness.png)

## Findings
- Sample minimum variance with 30 observations of 20 assets realised 24.4% true volatility, far worse than equal weight (16.2%), with gross exposure 3.55.
- Ledoit-Wolf shrinkage cut that to 16.1% and turnover from 4.57 to 1.46.
- At 30 observations risk parity was lowest (15.8%). From 60 observations Ledoit-Wolf minimum variance was lowest.
- Risk parity and equal weight barely improved with more data: they are stable but stay above the attainable 14.0%.
- By 500 observations sample and shrunk minimum variance were nearly the same.

## Limitations
- A factor model with a stationary covariance favours estimation; real covariances drift.
- Turnover between independent samples overstates rebalancing turnover of overlapping windows.
- No transaction costs, constraints or expected returns.

## Reproduce
```powershell
pip install -e ".[dev,research]"
python research/studies/003-portfolio-robustness/run.py
```
Software: rhystic_math 1.4.0, python 3.12.10, numpy 2.6.0, scipy 1.18.1, matplotlib 3.11.2 (win32).
