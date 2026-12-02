# News history test (GDELT tone)

Made by `tools/news_history_test.py`; plan `docs/NEWS_PLAN.md`. GDELT hourly tone for "(sensex OR nifty)", 01 Jan 2022 to 01 Dec 2026 (34,456 hours with coverage). Development 2022-2024; final 2025-26, once.

## Q1: does overnight tone call the day's direction before 9:15?

| Period | Days with tone | Called | Share called | Right | Always UP on the same days | Pass |
|---|---|---|---|---|---|---|
| dev | 654 | 407 | 62% | 56.0% | 57.0% | - |
| final | 425 | 259 | 61% | 53.7% | 50.6% | no |

Correlation of overnight tone z with the day's move: development +0.055, final +0.063.

## Q2: is the in-day call more often right when the news tone agrees?

| Period | Calls | Agree: calls / right | Disagree: calls / right | Difference | Pass |
|---|---|---|---|---|---|
| dev | 201 | 126 / 96.8% | 75 / 93.3% | +3.5% | no |
| final | 225 | 161 / 91.9% | 64 / 93.8% | -1.8% | no |

**Q2 pass (both periods): NO.**

## Q3: does skipping strongly negative-tone days help the bullish naked put 1%?

| Period | All trades: n / net | Skipping z <= -1.0: n / net | Skipped days: net | Pass |
|---|---|---|---|---|
| dev | 111 / 134,384 | 91 / 77,148 | 57,236 (20 days) | no |
| final | 125 / 132,779 | 103 / 62,307 | 70,472 (22 days) | no |

(Overnight tone only: the trade enters at the close, so the in-day tone adds little.)

**Q3 pass (both periods): NO.**

