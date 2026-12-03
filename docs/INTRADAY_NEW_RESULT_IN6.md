# Intraday part 2, round IN6: five new strategy families

Plan `docs/INTRADAY_NEW_PLAN.md`. Real prices: 15-minute shares and NIFTYBEES, daily option open / close.
Found Jul 2022-23, confirmed 2024. Cells tried: 17,484. Kept: **7**.

## Each family: closest to the 90% rule, and best ROI whatever the win rate (find years, information)

| Family | Trades in find years | Best win rate of a profitable cell | Its shape / situation | Best return on capital (Jul 2022-24) | Its shape / situation | Kept |
|---|---|---|---|---|---|---|
| N1 option OI walls | 5,898 | 96.6% (29 trades) | OI wall: call spread at the wall, wing 100; expiry=expiry day | 1.88% a trade (60 trades, 57% won) | OI wall: call spread at the wall, wing 200; trend=above 20-day & call wall=under 0.5% | 1 |
| N2 put-call ratio / distance | 20,505 | 100.0% (28 trades) | put spread 1% out, wing 200; expiry=expiry day | 2.87% a trade (51 trades, 69% won) | call spread 0.5% out, wing 200; gap=down | 6 |
| N3 NIFTYBEES last hour | 16,808 | 60.9% (23 trades) | NIFTYBEES: move to 10:15, enter 14:45, follow, stop 0.3%; first move=0.7%+ & vix=15-20 | -0.20% a trade (23 trades, 61% won) | NIFTYBEES: move to 10:15, enter 14:45, follow, stop 0.3%; first move=0.7%+ & vix=15-20 | 0 |
| N4 VWAP stretch | 3,002 | 66.7% (30 trades) | VWAP stretch 1 at 11:15, back to VWAP, no stop; gap=up & trend=above 20-day | 8.30% a trade (75 trades, 45% won) | VWAP stretch 1 at 12:15, back to VWAP, no stop; trend=above 20-day & expiry=not expiry day | 0 |
| N5 relative strength | 150,655 | 77.8% (27 trades) | relative strength at 11:15, fade, target 0.5%, stop 1.0%; vix=20+ & group=bottom 3 | 1.63% a trade (78 trades, 28% won) | relative strength at 10:15, continue, no target, stop 1.0%; gap=down big & vix=15-20 | 0 |

## Kept cells (best return on capital first)

| Family | Shape | Situation | Trades Jul 2022-24 | Won | Return on capital |
|---|---|---|---|---|---|
| N2 | call spread 0.5% out, wing 100 | vix=15-20 & expiry=expiry day | 35 | 91.4% | 10.55% |
| N2 | call spread 0.5% out, wing 200 | vix=15-20 & expiry=expiry day | 36 | 91.7% | 7.46% |
| N2 | put spread 1% out, wing 100 | expiry=expiry day | 50 | 100.0% | 5.58% |
| N2 | call spread 0.75% out, wing 100 | expiry=expiry day | 55 | 94.5% | 5.18% |
| N1 | OI wall: call spread at the wall + 50, wing 200 | expiry=expiry day | 31 | 96.8% | 3.83% |
| N2 | put spread 1% out, wing 200 | expiry=expiry day | 63 | 98.4% | 3.47% |
| N2 | call spread 0.75% out, wing 200 | expiry=expiry day | 71 | 94.4% | 2.38% |

## Portfolios Jul 2022-24 (Rs 1.5 lakh; options morning budget Rs 31,500; shares 5 a day)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Pass |
|---|---|---|---|---|---|---|---|---|---|
| all families (stress 1.77%) | 252 | 8.4 | 95.2% | 112,347 | **2.50%** | -2.4% (2024-07) | 1.6% | yes | no |
| N1 option OI walls (stress 0.24%) | 31 | 1.0 | 96.8% | 14,804 | **0.33%** | -0.2% (2023-03) | 0.2% | yes | no |
| N2 put-call ratio / distance (stress 1.64%) | 236 | 7.9 | 94.9% | 104,548 | **2.32%** | -2.7% (2023-12) | 2.0% | yes | no |

No portfolio passes every mark on Jul 2022-24. Final not run.
