# Intraday loop: result

Plan: `docs/INTRADAY_LOOP_PLAN.md`; rounds: `docs/INTRADAY_LOOP_LOG.md`. Rs 1.5 lakh; real daily open / high / low / close; worse case when a stop and a target could both fire.

## Round IN1: shares in-day

- Cells tried: 7,008 (292 situations x 24 shapes); share-days 121,600. Kept on 2022-23 and confirmed on 2024: **0**.

Highest 2022-23 win rate of a PROFITABLE cell, per shape (base costs, 20+ trades):

| Shape | Situation | Won | Trades | Net Rs |
|---|---|---|---|---|
| buy at the open, target 1.0%, stop 3% | share gap=down 1%+ & weekday=Tue | 75.1% | 381 | 70,802 |
| short at the open, target 1.0%, stop 3% | nifty gap=up & vix=20+ | 70.8% | 2200 | 76,500 |
| buy at the open, target 2.0%, stop 3% | share gap=down 1%+ & weekday=Tue | 67.5% | 381 | 302,650 |
| short at the open, target 1.0%, stop 2% | nifty gap=down & vix=under 12 | 65.4% | 1400 | 188,687 |
| short at the open, target 2.0%, stop 3% | share gap=up 1%+ & weekday=Thu | 62.4% | 1037 | 378,055 |
| buy at the open, no target, stop 3% | share gap=down 1%+ & weekday=Tue | 62.2% | 381 | 540,616 |
| buy at the open, target 2.0%, stop 2% | share gap=down 1%+ & weekday=Tue | 60.6% | 381 | 194,487 |
| short at the open, no target, stop 3% | nifty gap=down & vix=under 12 | 59.6% | 1400 | 663,674 |
| short at the open, target 2.0%, stop 2% | nifty gap=down & vix=under 12 | 59.5% | 1400 | 601,398 |
| short at the open, no target, stop 2% | nifty gap=down & vix=under 12 | 58.3% | 1400 | 646,025 |
| buy at the open, no target, stop 2% | share gap=down 1%+ & weekday=Tue | 57.0% | 381 | 412,328 |
| short at the open, target 2.0%, stop 1% | nifty gap=down & vix=under 12 | 49.2% | 1400 | 285,296 |
| short at the open, no target, stop 1% | nifty gap=down & vix=under 12 | 48.6% | 1400 | 361,948 |
| buy at the open, target 2.0%, stop 1% | share gap=down 1%+ & weekday=Tue | 45.7% | 381 | 110,767 |
| buy at the open, no target, stop 1% | share gap=down 1%+ & weekday=Tue | 44.1% | 381 | 304,739 |

