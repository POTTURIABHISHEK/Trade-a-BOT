# Day types: cross-check, 2017 to 2024

Made by `tools/cross_check_day_types.py`; definitions are written at the top of that file. A study of past days: **it proves no cause and reports no profit.** 2025 and 2026 are not used.

## 1. Were the labels worked out correctly?

The labels were worked out a second time, by separate code, from the raw NIFTY and VIX closes: **1,975 of 1,975 agree** (0 differ).

## 2. How each type ended (close against previous close)

| Type | Days | Ended up | Flat | Ended down | Open-to-close up / flat / down |
|---|---|---|---|---|---|
| bullish | 446 | 40% | 32% | 29% | 29% / 35% / 36% |
| bearish | 67 | 45% | 10% | 45% | 33% / 24% / 43% |
| sideways | 578 | 42% | 28% | 30% | 33% / 34% / 33% |
| high volatility | 177 | 51% | 14% | 35% | 44% / 14% / 43% |
| unclear | 707 | 38% | 29% | 33% | 31% / 30% / 39% |
| ALL DAYS | 1,975 | 41% | 27% | 32% | 32% / 31% / 37% |

## 3. Did the type hold? By year

| Year | bullish: held / flat / reversed | bearish: held / flat / reversed | sideways: stayed flat | high volatility: big swing |
|---|---|---|---|---|
| 2017 | 15 / 25 / 17 of 57 | no days | 28 of 90 (31%) | 2 of 4 (50%) |
| 2018 | 26 / 24 / 15 of 65 | 15 / 0 / 8 of 23 | 21 of 64 (33%) | 6 of 8 (75%) |
| 2019 | 16 / 6 / 10 of 32 | 5 / 4 / 6 of 15 | 23 of 98 (23%) | 12 of 16 (75%) |
| 2020 | 27 / 11 / 15 of 53 | no days | 10 of 49 (20%) | 97 of 99 (98%) |
| 2021 | 30 / 26 / 21 of 77 | no days | 13 of 61 (21%) | 12 of 14 (86%) |
| 2022 | 17 / 15 / 18 of 50 | 1 / 1 / 5 of 7 | 11 of 45 (24%) | 21 of 22 (95%) |
| 2023 | 34 / 19 / 19 of 72 | 2 / 1 / 4 of 7 | 26 of 76 (34%) | 3 of 5 (60%) |
| 2024 | 12 / 15 / 13 of 40 | 7 / 1 / 7 of 15 | 30 of 95 (32%) | 7 of 9 (78%) |
| All | 177 / 141 / 128 of 446 | 30 / 7 / 30 of 67 | 162 of 578 (28%) | 160 of 177 (90%) |

For comparison, among all days 27% ended flat and 50% had a swing above the middle value.

## 4. The reversal type (during the day)

NIFTY went 0.75% or more against the label, measured from the open, at some time:

| Type | Days | Had that move against it | ...of those, still ended with the label | ...ended against it |
|---|---|---|---|---|
| bullish | 446 | 108 (24%) | 15 | 73 |
| bearish | 67 | 20 (30%) | 1 | 18 |

## 5. Why did days reverse? Testing each possible reason

For each fact: how often it appeared on **reversed** days and on days that **held**. A reason that appears just as often on both explains nothing.

### bullish days

| Known | Fact | 2017-2021: on reversed / on held | 2022-2024: on reversed / on held | 2017-2021: chance of reversal with / without the fact | 2022-2024: chance of reversal with / without the fact | Accepted |
|---|---|---|---|---|---|---|
| before the open | Came after a weekend or holiday | 23% / 28% | 28% / 33% | 36% / 42% (50 days with) | 40% / 46% (35 days with) | no |
| before the open | Most shares moved against the label the previous day | 21% / 15% | 6% / 8% | 48% / 39% (33 days with) | 38% / 45% (8 days with) | no |
| before the open | Price already stretched far in the label's direction | 72% / 79% | 64% / 73% | 38% / 48% (146 days with) | 41% / 51% (78 days with) | no |
| before the open | Previous day had a wide range | 13% / 7% | 12% / 10% | 56% / 39% (18 days with) | 50% / 44% (12 days with) | no |
| before the open | NIFTY moved against the label the previous day (0.25%+) | 21% / 24% | 28% / 19% | 37% / 42% (43 days with) | 54% / 41% (26 days with) | no |
| before the open | NIFTY made a big move WITH the label the previous day (1%+) | 10% / 10% | 0% / 11% | 42% / 40% (19 days with) | 0% / 47% (7 days with) | no |
| before the open | Previous close was in the weak third of its range (for the label) | 31% / 27% | 36% / 24% | 44% / 39% (55 days with) | 55% / 40% (33 days with) | no |
| before the open | India VIX was high or extreme | 11% / 12% | 16% / 11% | 37% / 38% (19 days with) | 53% / 43% (15 days with) | no |
| before the open | India VIX rose 5% or more the previous day | 10% / 7% | 8% / 8% | 50% / 40% (16 days with) | 44% / 44% (9 days with) | no |
| at 9:15 | Opened against the label (gap 0.5%+) | 12% / 1% | 16% / 3% | 90% / 38% (10 days with) | 80% / 41% (10 days with) | **yes** |
| at 9:15 | Opened far WITH the label (gap 0.5%+) | 12% / 18% | 2% / 21% | 30% / 43% (30 days with) | 7% / 49% (14 days with) | no |
| at 9:15 | At the open, most large shares went against the label (65%+) | 24% / 3% | 26% / 3% | 86% / 35% (22 days with) | 87% / 38% (15 days with) | **yes** |

Days compared: 2017-2021: 78 reversed, 114 held; 2022-2024: 50 reversed, 63 held

### bearish days

| Known | Fact | 2017-2021: on reversed / on held | 2022-2024: on reversed / on held | 2017-2021: chance of reversal with / without the fact | 2022-2024: chance of reversal with / without the fact | Accepted |
|---|---|---|---|---|---|---|
| before the open | Came after a weekend or holiday | 29% / 20% | 19% / 30% | 50% / 38% (8 days with) | 50% / 65% (6 days with) | too few days |
| before the open | Most shares moved against the label the previous day | 21% / 20% | 19% / 30% | 43% / 41% (7 days with) | 50% / 65% (6 days with) | too few days |
| before the open | Price already stretched far in the label's direction | 79% / 50% | 75% / 50% | 52% / 23% (21 days with) | 71% / 44% (17 days with) | too few days |
| before the open | Previous day had a wide range | 21% / 20% | 19% / 10% | 43% / 41% (7 days with) | 75% / 59% (4 days with) | too few days |
| before the open | NIFTY moved against the label the previous day (0.25%+) | 21% / 35% | 31% / 30% | 30% / 46% (10 days with) | 62% / 61% (8 days with) | too few days |
| before the open | NIFTY made a big move WITH the label the previous day (1%+) | 21% / 20% | 12% / 10% | 43% / 41% (7 days with) | 67% / 61% (3 days with) | too few days |
| before the open | Previous close was in the weak third of its range (for the label) | 29% / 25% | 25% / 20% | 44% / 40% (9 days with) | 67% / 60% (6 days with) | too few days |
| before the open | India VIX was high or extreme | 57% / 75% | 50% / 30% | 35% / 55% (23 days with) | 73% / 53% (11 days with) | too few days |
| before the open | India VIX rose 5% or more the previous day | 7% / 25% | 6% / 10% | 17% / 46% (6 days with) | 50% / 62% (2 days with) | too few days |
| at 9:15 | Opened against the label (gap 0.5%+) | 21% / 10% | 19% / 10% | 60% / 38% (5 days with) | 75% / 59% (4 days with) | too few days |
| at 9:15 | Opened far WITH the label (gap 0.5%+) | 0% / 45% | 0% / 10% | 0% / 56% (9 days with) | 0% / 64% (1 days with) | too few days |
| at 9:15 | At the open, most large shares went against the label (65%+) | 57% / 15% | 94% / 30% | 73% / 26% (11 days with) | 83% / 12% (18 days with) | too few days |

Days compared: 2017-2021: 14 reversed, 20 held; 2022-2024: 16 reversed, 10 held

## 6. Result

**2 of 24 facts met the rule.** bullish: Opened against the label (gap 0.5%+) (at 9:15); bullish: At the open, most large shares went against the label (65%+) (at 9:15)

## 7. Follow-up, added after seeing the result: what happened AFTER the open?

The two accepted facts are already inside the day's change from the previous close. A warning helps at 9:15 only if the price then goes on falling more often than usual. Bullish days:

| Group | Years | Days | Ended down from previous close | From the open: up / flat / down | Average open to close |
|---|---|---|---|---|---|
| All bullish days | 2017-2021 | 284 | 27% | 28% / 35% / 37% | -0.12% |
| All bullish days | 2022-2024 | 162 | 31% | 32% / 35% / 33% | -0.03% |
| Opened 0.5% or more down | 2017-2021 | 12 | 75% | 42% / 17% / 42% | -0.03% |
| Opened 0.5% or more down | 2022-2024 | 11 | 73% | 45% / 18% / 36% | +0.24% |
| 65% or more of large shares opened down | 2017-2021 | 32 | 59% | 31% / 34% / 34% | -0.11% |
| 65% or more of large shares opened down | 2022-2024 | 18 | 72% | 33% / 28% / 39% | +0.01% |
| Neither warning | 2017-2021 | 252 | 23% | 27% / 35% / 37% | -0.12% |
| Neither warning | 2022-2024 | 143 | 25% | 32% / 36% / 32% | -0.04% |

## Limits

- A fact that passes goes together with reversals. It does not show it caused them.
- News, global markets, FII flows and events are not in the saved project data, so a news reason cannot be seen here.
- The 9:15 facts use the saved NIFTY open, which has not been confirmed against NSE's index files.
- Several facts are tried; one can pass by luck.
