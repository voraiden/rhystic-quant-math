# 002. Statistical significance of trading performance

**Status: draft study.** Produced with AI assistance (Claude), not reviewed by a person, not peer reviewed.

**Data: synthetic.** Every number below comes from the simulation in [run.py](run.py); no market data is used.

## Question
How often does a strategy with no skill pass a Sharpe significance test?

## Hypothesis (stated before the run)
The iid test holds near 5% for long independent samples, is too lenient for short and autocorrelated ones, and selecting the best of many trials inflates passes unless deflated.

## Assumptions
- True mean return is zero in every simulation, so every pass is a false positive.
- Strategies in the selection experiment are independent.

## Methodology
4000 simulated series per cell; two-sided 5% test with `sharpe_p_value` (iid) and `sharpe_t_stat_autocorr` (Newey-West). Selection: 500 repetitions of choosing the best of N series of 252 observations, judged by PSR against zero and by the deflated Sharpe ratio. PSR and DSR assume normal moments here because the data are normal.

Random seed: 2.

## Results
| Returns | Observations | iid test | Newey-West test |
|---|---|---|---|
| normal | 20 | 0.065 | 0.091 |
| normal | 60 | 0.052 | 0.068 |
| normal | 252 | 0.050 | 0.059 |
| normal | 1260 | 0.051 | 0.056 |
| student t(4) | 20 | 0.056 | 0.084 |
| student t(4) | 60 | 0.055 | 0.071 |
| student t(4) | 252 | 0.051 | 0.061 |
| student t(4) | 1260 | 0.047 | 0.053 |
| negative skew | 20 | 0.098 | 0.116 |
| negative skew | 60 | 0.064 | 0.080 |
| negative skew | 252 | 0.057 | 0.065 |
| negative skew | 1260 | 0.052 | 0.055 |
| autocorrelated | 20 | 0.173 | 0.148 |
| autocorrelated | 60 | 0.160 | 0.094 |
| autocorrelated | 252 | 0.151 | 0.066 |
| autocorrelated | 1260 | 0.157 | 0.060 |

| Strategies tried | Mean best annualised Sharpe | PSR passes | DSR passes |
|---|---|---|---|
| 1 | 0.01 | 0.056 | 0.056 |
| 5 | 1.18 | 0.226 | 0.000 |
| 20 | 1.92 | 0.686 | 0.000 |
| 100 | 2.54 | 0.998 | 0.000 |

![false positives](false-positives.png)

## Findings
- With independent normal returns the iid test stayed near 5% from 60 observations up (6.5% at 20).
- Negative skew raised false positives to 9.8% at 20 observations; the effect faded with length.
- With autocorrelation 0.3 the iid test passed about 15% to 17% of skill-free series at every length. More data did not help.
- The Newey-West version brought that down to 6.0% at 1260 observations but over-rejected in short samples (15% at 20, 9% at 60), and for short independent data it was worse than the iid test. Part of the hypothesis was therefore wrong: it is not a free improvement.
- Choosing the best of 100 skill-free strategies gave a mean annualised Sharpe of 2.54, and PSR against zero passed it 99.8% of the time.
- The deflated Sharpe ratio passed none of the best-of-5, 20 or 100 selections in 500 repetitions each. That is far below 5%: with independent trials it is a conservative screen, and this study did not measure how often it also rejects real skill.

## Limitations
- Independent trials overstate the inflation that correlated parameter sweeps would produce.
- Monte Carlo error on a rate near 0.05 is about 0.007 (4000 trials) and larger for selection.
- One autocorrelation level; no volatility clustering.

## Reproduce
```powershell
pip install -e ".[dev,research]"
python research/studies/002-sharpe-significance/run.py
```
Software: rhystic_math 1.4.0, python 3.12.10, numpy 2.6.0, scipy 1.18.1, matplotlib 3.11.2 (win32).
