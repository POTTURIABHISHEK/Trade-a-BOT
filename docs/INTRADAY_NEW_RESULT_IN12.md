# Intraday round IN12: why the IN11 share strategies lose, and cutting the losses

Plan: `docs/INTRADAY_LOOP_LOG.md`, round IN12. Trades: the IN11 portfolio (5 a day), Jul 2016 - 2024.

## A. Drop the cells that lost money in 2016-21 (chosen on 2016-21, scored on 2022-24)

Cells dropped: 4.

| Setting | Trades | Won | Net Rs | Loss money Rs | Avg loss Rs | Worst Rs |
|---|---|---|---|---|---|---|
| 2022-24 as IN11 | 712 | 90.4% | 107,215 | -220,964 | -3,249 | -21,211 |
| 2022-24 without the dropped cells | 616 | 90.4% | 82,556 | -208,198 | -3,529 | -21,211 |

(Dropping cells removes their trades; the freed places are not refilled here, so this is a lower bound on the trades.)

## B. Stop and time exit on real 15-minute bars (2022-24 trades whose share has 15-minute bars)

Trades replayed: 288 (losses by the daily result: 31). No-rule replay agrees with the daily result (win / loss) on 94% of trades.

### Every rule, Jul 2022 - 2023 (where the rule is chosen)

| Setting | Trades | Won | Net Rs | Loss money Rs | Avg loss Rs | Worst Rs |
|---|---|---|---|---|---|---|
| stop none, time exit none | 148 | 84.5% | 5,852 | -56,962 | -2,477 | -5,379 |
| stop none, time exit 10:15 | 148 | 73.6% | 2,045 | -52,304 | -1,341 | -3,113 |
| stop none, time exit 11:15 | 148 | 76.4% | 7,728 | -49,722 | -1,421 | -5,004 |
| stop none, time exit 12:15 | 148 | 77.0% | 2,442 | -55,970 | -1,646 | -5,203 |
| stop none, time exit 13:15 | 148 | 79.7% | -6,889 | -66,455 | -2,215 | -7,932 |
| stop 1.0%, time exit none | 148 | 66.9% | -31,611 | -81,292 | -1,659 | -1,729 |
| stop 1.0%, time exit 10:15 | 148 | 60.8% | -37,568 | -82,468 | -1,422 | -1,729 |
| stop 1.0%, time exit 11:15 | 148 | 62.8% | -36,826 | -83,825 | -1,524 | -1,729 |
| stop 1.0%, time exit 12:15 | 148 | 62.8% | -37,011 | -84,448 | -1,535 | -1,729 |
| stop 1.0%, time exit 13:15 | 148 | 64.2% | -35,110 | -83,166 | -1,569 | -1,729 |
| stop 1.5%, time exit none | 148 | 72.3% | -35,598 | -89,458 | -2,182 | -2,479 |
| stop 1.5%, time exit 10:15 | 148 | 64.2% | -43,146 | -90,658 | -1,711 | -2,479 |
| stop 1.5%, time exit 11:15 | 148 | 66.9% | -38,978 | -89,111 | -1,819 | -2,479 |
| stop 1.5%, time exit 12:15 | 148 | 66.9% | -41,943 | -92,513 | -1,888 | -2,479 |
| stop 1.5%, time exit 13:15 | 148 | 69.6% | -40,129 | -91,853 | -2,041 | -2,479 |
| stop 2.0%, time exit none | 148 | 77.7% | -30,086 | -88,129 | -2,671 | -3,230 |
| stop 2.0%, time exit 10:15 | 148 | 68.2% | -34,444 | -85,091 | -1,810 | -3,230 |
| stop 2.0%, time exit 11:15 | 148 | 70.9% | -28,222 | -81,490 | -1,895 | -3,230 |
| stop 2.0%, time exit 12:15 | 148 | 71.6% | -30,055 | -84,285 | -2,007 | -3,230 |
| stop 2.0%, time exit 13:15 | 148 | 74.3% | -32,396 | -87,779 | -2,310 | -3,230 |
| stop 3.0%, time exit none | 148 | 81.8% | -17,577 | -78,302 | -2,900 | -4,732 |
| stop 3.0%, time exit 10:15 | 148 | 70.9% | -18,928 | -71,188 | -1,656 | -4,721 |
| stop 3.0%, time exit 11:15 | 148 | 73.6% | -12,972 | -68,333 | -1,752 | -4,732 |
| stop 3.0%, time exit 12:15 | 148 | 74.3% | -17,852 | -74,174 | -1,952 | -4,732 |
| stop 3.0%, time exit 13:15 | 148 | 77.0% | -24,394 | -81,870 | -2,408 | -4,732 |

Chosen (highest net with 90%+ won, Jul 2022 - 2023): **stop none, time exit none**.

### Check on 2024 (not used to choose)

| Setting | Trades | Won | Net Rs | Loss money Rs | Avg loss Rs | Worst Rs |
|---|---|---|---|---|---|---|
| no rule (as IN11) | 140 | 86.4% | 5,620 | -57,683 | -3,036 | -22,606 |
| stop none, time exit none | 140 | 86.4% | 5,620 | -57,683 | -3,036 | -22,606 |

2024 check: FAILED.

## The IN11 portfolio on 2022-24, with the chosen rule where 15-minute bars exist

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Pass |
|---|---|---|---|---|---|---|---|---|---|
| as IN11 | 712 | 19.8 | 90.4% | 107,215 | **1.99%** | -13.7% (2024-11) | 7.7% | yes |
| with stop none, time exit none | 712 | 19.8 | 88.9% | 78,403 | **1.45%** | -19.4% (2022-10) | 13.1% | yes |
| with stop none, time exit none and without the dropped cells | 616 | 17.1 | 88.5% | 51,182 | **0.95%** | -20.0% (2022-10) | 14.3% | yes |

Best ROI here 1.45% a month; F&O mark 5.56%. Final 2025 - Nov 2026 not run: the ROI mark is not reached.
