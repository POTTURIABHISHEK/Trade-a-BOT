# Intraday round IN13: calendar effects and pair trades (shares), with guards against chance

Plan: `docs/INTRADAY_LOOP_LOG.md`, round IN13. Daily NSE files, top 200 shares, Jul 2016 - 2024.

## C1 calendar effects

Cells tried: 23,364. Kept by the cell marks: **0**.
Guard 2 (calendar labels shuffled across days, 3 times): kept by chance [0, 0, 0] (average 0) vs 0 real.
Guard 1 (real 15-minute bars, 2022-24): cells with 20+ replayed trades 0; still 90%+ won with profit: **0**.

## P1 pair trades

Pair-days: 14,170. Cells tried: 2,298. Kept: **0**.

| Shape | Situation | Find trades | Won (find) | Won 2022-24 | Return on margin a trade |
|---|---|---|---|---|---|
| pair: short the share that gapped more, buy its partner, out at the close | NIFTY gap=down big & weekday=Wed | 104 | 68.3% | 59.0% | 2.86% |
| pair: short the share that gapped more, buy its partner, out at the close | gap difference=3%+ & weekday=Fri | 106 | 67.9% | 50.5% | 1.62% |
| pair: short the share that gapped more, buy its partner, out at the close | gap difference=3%+ & leader prev move=up 3%+ | 105 | 67.6% | 58.6% | 3.28% |
| pair: short the share that gapped more, buy its partner, out at the close | leader open vs yesterday=above yesterday's high & NIFTY gap=flat | 314 | 66.9% | 52.2% | 0.78% |
| pair: short the share that gapped more, buy its partner, out at the close | gap difference=3%+ & leader 5-day move=up 5%+ | 120 | 66.7% | 55.4% | 2.28% |
| pair: short the share that gapped more, buy its partner, out at the close | leader gap=down 0.5-2% & leader vs 20-day=5%+ below | 135 | 66.7% | 63.4% | 1.99% |
| pair: short the share that gapped more, buy its partner, out at the close | gap difference=3%+ & VIX=20+ | 306 | 65.7% | 54.5% | 2.64% |
| pair: short the share that gapped more, buy its partner, out at the close | leader gap=up 2%+ & leader 5-day move=up 5%+ | 317 | 65.3% | 54.4% | 1.83% |

No portfolio passes every mark on both Jul 2016-24 and 2022-24. Final not run.
