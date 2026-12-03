# Intraday round IN8: stock-option spreads on gap days, and the morning budget by worst case

Plan: `docs/INTRADAY_LOOP_LOG.md`, round IN8. Real daily stock-option open / close; lot = Rs 15 lakh / price (assumed: the file has no lot); out at the real close.

S1 trades tried: 7,770 on 1,257 share-days (find years 151). Cells tried (all): 22,535. Kept S1: **0**; index cells kept: 55.

## S1: closest to the 90% rule (profitable cells, find years)

| Shape | Situation | Trades | Won | Net Rs | Return on capital Jul 2022-24 |
|---|---|---|---|---|---|
| stock spread fade the gap, 5% out, wing 1 strike | vix=12-15 | 20 | 75.0% | 82,421 | 8.55% |
| stock spread fade the gap, 5% out, wing 1 strike | vix=12-15 & gap size=4%+ | 20 | 75.0% | 82,421 | 8.55% |
| stock spread fade the gap, 3% out, wing 2 strikes | gap side=down | 23 | 73.9% | 83,755 | 20.10% |
| stock spread fade the gap, 3% out, wing 2 strikes | gap size=4%+ & gap side=down | 23 | 73.9% | 83,755 | 20.10% |
| stock spread fade the gap, 5% out, wing 1 strike | trend=above 20-day | 41 | 68.3% | 105,615 | 10.04% |
| stock spread fade the gap, 5% out, wing 1 strike | trend=above 20-day & gap size=4%+ | 41 | 68.3% | 105,615 | 10.04% |
| stock spread fade the gap, 5% out, wing 1 strike | trend=above 20-day & gap side=up | 22 | 68.2% | 57,785 | 9.45% |
| stock spread fade the gap, 3% out, wing 1 strike | trend=above 20-day & gap side=down | 27 | 66.7% | 31,160 | 12.60% |

## Portfolios Jul 2022-24 on today's calendar (Rs 1.5 lakh; morning budget Rs 31,500)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Pass |
|---|---|---|---|---|---|---|---|---|---|
| index cells, budget adds both sides (as IN7) (stress 2.03%) | 312 | 10.4 | 95.2% | 127,462 | **2.83%** | -7.6% (2023-07) | 5.7% | NO | no |
| index cells, budget by worst case (puts vs calls) (stress 2.04%) | 407 | 13.6 | 94.3% | 138,103 | **3.07%** | -12.1% (2023-01) | 8.8% | NO | no |

No portfolio passes every mark on Jul 2022-24. Final not run.
