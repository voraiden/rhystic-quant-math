# 004. Volatility estimation from daily bars

**Status: draft study.** Produced with AI assistance (Claude), not reviewed by a person, not peer reviewed.

**Data: synthetic.** Every number below comes from the simulation in [run.py](run.py); no market data is used.

## Question
How biased and how noisy are four daily-bar volatility estimators, and what breaks them?

## Hypothesis (stated before the run)
Range estimators are far more efficient but biased low with coarse sampling; drift biases Parkinson and Garman-Klass but not Rogers-Satchell; overnight gaps bias all range estimators low.

## Assumptions
- Gaussian log-price random walk, true annual volatility 20%, constant within the sample.
- 22 daily bars per estimate. High and low come from the observed points only.

## Methodology
2000 simulated months per case (500 for 4680 observations per day). Bias and efficiency are computed for variance (volatility squared). Efficiency is the variance of the close-to-close estimate divided by that of the estimator.

Random seed: 4.

## Results
### Sampling frequency (no drift, no gaps)
| Case | Estimator | Mean volatility | Variance bias | Efficiency vs close-to-close |
|---|---|---|---|---|
| 13 per day | close-to-close | 0.1966 | -1.2% | 1.00 |
| 13 per day | Parkinson | 0.1656 | -31.0% | 6.78 |
| 13 per day | Garman-Klass | 0.1513 | -42.5% | 13.18 |
| 13 per day | Rogers-Satchell | 0.1494 | -43.7% | 8.57 |
| 78 per day | close-to-close | 0.1977 | +0.0% | 1.00 |
| 78 per day | Parkinson | 0.1849 | -14.1% | 5.65 |
| 78 per day | Garman-Klass | 0.1791 | -19.5% | 9.35 |
| 78 per day | Rogers-Satchell | 0.1788 | -19.7% | 6.93 |
| 390 per day | close-to-close | 0.1984 | +0.7% | 1.00 |
| 390 per day | Parkinson | 0.1930 | -6.5% | 5.34 |
| 390 per day | Garman-Klass | 0.1903 | -9.2% | 8.72 |
| 390 per day | Rogers-Satchell | 0.1900 | -9.4% | 6.87 |
| 4680 per day | close-to-close | 0.1981 | +0.5% | 1.00 |
| 4680 per day | Parkinson | 0.1977 | -1.8% | 5.25 |
| 4680 per day | Garman-Klass | 0.1969 | -2.8% | 8.56 |
| 4680 per day | Rogers-Satchell | 0.1968 | -2.8% | 6.76 |

### Broken assumptions (390 per day)
| Case | Estimator | Mean volatility | Variance bias | Efficiency vs close-to-close |
|---|---|---|---|---|
| base | close-to-close | 0.1984 | +0.7% | 1.00 |
| base | Parkinson | 0.1930 | -6.5% | 5.34 |
| base | Garman-Klass | 0.1903 | -9.2% | 8.72 |
| base | Rogers-Satchell | 0.1900 | -9.4% | 6.87 |
| drift 100% per year | close-to-close | 0.2080 | +10.5% | 1.00 |
| drift 100% per year | Parkinson | 0.1966 | -2.9% | 5.49 |
| drift 100% per year | Garman-Klass | 0.1915 | -8.0% | 9.39 |
| drift 100% per year | Rogers-Satchell | 0.1896 | -9.7% | 7.70 |
| 30% of variance overnight | close-to-close | 0.1985 | +0.8% | 1.00 |
| 30% of variance overnight | Parkinson | 0.1614 | -34.6% | 10.70 |
| 30% of variance overnight | Garman-Klass | 0.1593 | -36.4% | 16.61 |
| 30% of variance overnight | Rogers-Satchell | 0.1591 | -36.5% | 12.67 |

![bias](bias.png)

## Findings
- All three range estimators were biased low, severely with coarse sampling (variance -31% to -44% at 13 observations per day) and mildly at 4680 (-2% to -3%).
- Their variance was 5 to 13 times lower than close-to-close. Garman-Klass was the most efficient here.
- A 100% annual drift pushed the zero-mean close-to-close estimate up (+10.5%). Rogers-Satchell hardly moved (-9.4% to -9.7%). Parkinson and Garman-Klass moved upward, which in this case offset part of their sampling bias rather than making them look worse.
- With 30% of variance overnight the range estimators were about 35% low. Their high efficiency in that case is worthless because they measure the wrong quantity.

## Limitations
- No microstructure noise, jumps or volatility clustering; real ranges behave worse.
- `realized_volatility` assumes zero mean, so drift also enters the close-to-close estimate.
- Efficiency figures depend on the 22-day sample.

## Reproduce
```powershell
pip install -e ".[dev,research]"
python research/studies/004-volatility-estimation/run.py
```
Software: rhystic_math 1.4.0, python 3.12.10, numpy 2.6.0, scipy 1.18.1, matplotlib 3.11.2 (win32).
