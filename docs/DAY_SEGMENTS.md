# Past days by segment, 2017 to 2024

Made by `tools/segment_days.py`. Definitions: `FACTOR_TEST_PLAN.md`. **No outcome is shown and no segment is proven to predict anything.** 2025 and 2026 are not listed. Every day is in `data/quality_results/day_segments_2017_2024.csv`.

Trading days: **1,975** (weekend special sessions left out).

## Main day type

| Year | unclear | sideways | bullish | high volatility | bearish |
|---|---|---|---|---|---|
| 2017 | 97 | 90 | 57 | 4 | 0 |
| 2018 | 86 | 64 | 65 | 8 | 23 |
| 2019 | 83 | 98 | 32 | 16 | 15 |
| 2020 | 49 | 49 | 53 | 99 | 0 |
| 2021 | 96 | 61 | 77 | 14 | 0 |
| 2022 | 124 | 45 | 50 | 22 | 7 |
| 2023 | 85 | 76 | 72 | 5 | 7 |
| 2024 | 87 | 95 | 40 | 9 | 15 |
| All | 707 | 578 | 446 | 177 | 67 |

## Time closed

| Year | one night | normal weekend | weekday holiday |
|---|---|---|---|
| 2017 | 193 | 43 | 12 |
| 2018 | 183 | 49 | 14 |
| 2019 | 182 | 45 | 17 |
| 2020 | 195 | 43 | 12 |
| 2021 | 189 | 46 | 13 |
| 2022 | 188 | 49 | 11 |
| 2023 | 184 | 46 | 15 |
| 2024 | 185 | 45 | 16 |
| All | 1499 | 366 | 110 |

## Opening gap (known 9:15)

| Year | neither | gap up | gap down |
|---|---|---|---|
| 2017 | 220 | 22 | 6 |
| 2018 | 199 | 28 | 19 |
| 2019 | 215 | 22 | 7 |
| 2020 | 127 | 88 | 35 |
| 2021 | 159 | 67 | 22 |
| 2022 | 137 | 59 | 52 |
| 2023 | 215 | 21 | 9 |
| 2024 | 206 | 25 | 15 |
| All | 1478 | 332 | 165 |

## Share strength, previous session

| Year | mixed | broad up | broad down |
|---|---|---|---|
| 2017 | 141 | 70 | 37 |
| 2018 | 121 | 56 | 69 |
| 2019 | 138 | 44 | 62 |
| 2020 | 132 | 72 | 46 |
| 2021 | 138 | 67 | 43 |
| 2022 | 119 | 74 | 55 |
| 2023 | 144 | 72 | 29 |
| 2024 | 130 | 79 | 37 |
| All | 1063 | 534 | 378 |

## Previous session's range

| Year | neither | narrow | wide |
|---|---|---|---|
| 2017 | 174 | 43 | 31 |
| 2018 | 179 | 37 | 30 |
| 2019 | 179 | 35 | 30 |
| 2020 | 170 | 43 | 37 |
| 2021 | 173 | 39 | 36 |
| 2022 | 174 | 40 | 34 |
| 2023 | 183 | 40 | 22 |
| 2024 | 161 | 45 | 40 |
| All | 1393 | 322 | 260 |

## Stretch from the 20-day average

| Year | neither | stretched up | stretched down |
|---|---|---|---|
| 2017 | 138 | 98 | 12 |
| 2018 | 136 | 70 | 40 |
| 2019 | 178 | 43 | 23 |
| 2020 | 151 | 71 | 28 |
| 2021 | 155 | 82 | 11 |
| 2022 | 136 | 67 | 45 |
| 2023 | 149 | 79 | 17 |
| 2024 | 178 | 41 | 27 |
| All | 1221 | 551 | 203 |

## India VIX state

| Year | normal | calm | high | unknown | extreme |
|---|---|---|---|---|---|
| 2017 | 10 | 0 | 8 | 228 | 2 |
| 2018 | 112 | 10 | 76 | 0 | 48 |
| 2019 | 136 | 57 | 23 | 0 | 28 |
| 2020 | 142 | 26 | 63 | 0 | 19 |
| 2021 | 142 | 105 | 1 | 0 | 0 |
| 2022 | 116 | 51 | 65 | 0 | 16 |
| 2023 | 51 | 185 | 9 | 0 | 0 |
| 2024 | 131 | 12 | 70 | 0 | 33 |
| All | 840 | 446 | 315 | 228 | 146 |

## How complete is each day?

**1,747 of 1,975** days have all seven segments known. A main type of "unclear" counts as known: the data was read, but the day fits no type. Expiry days are listed only from 2022.

| Segment | Days unknown |
|---|---|
| Main day type | 0 |
| Time closed | 0 |
| Opening gap (known 9:15) | 0 |
| Share strength, previous session | 0 |
| Previous session's range | 0 |
| Stretch from the 20-day average | 0 |
| India VIX state | 228 |

## What happens when segments are joined

"Kinds" are the different mixes that really occurred. A test needs about 100 days of a kind to find a pattern and 50 more to check it.

| Segments joined | Kinds | Kinds with 100+ days | Days in those | Kinds with under 30 days |
|---|---|---|---|---|
| Main day type | 5 | 4 | 1,908 (97%) | 0 |
| Main day type, Time closed | 15 | 6 | 1,684 (85%) | 4 |
| Main day type, Time closed, Opening gap (known 9:15) | 43 | 3 | 1,055 (53%) | 30 |
| Main day type, Time closed, Opening gap (known 9:15), Share strength, previous session | 112 | 4 | 732 (37%) | 97 |
| Main day type, Time closed, Opening gap (known 9:15), Share strength, previous session, Previous session's range | 244 | 3 | 472 (24%) | 229 |
| Main day type, Time closed, Opening gap (known 9:15), Share strength, previous session, Previous session's range, Stretch from the 20-day average | 391 | 3 | 349 (18%) | 380 |
| Main day type, Time closed, Opening gap (known 9:15), Share strength, previous session, Previous session's range, Stretch from the 20-day average, India VIX state | 745 | 0 | 0 (0%) | 739 |

## Double check of NIFTY's opening price (factor test step 0)

Compared with the NIFTYBEES fund in NSE's own daily files on 1,975 days. The two gaps differ by more than 0.5 points on **936 days (47.4%)**; the limit is 3%: **over the limit: the opening gap is not yet confirmed** (see the step 0 result in `FACTOR_TEST_PLAN.md`, including which price looks wrong). Both give the same gap-up / gap-down / neither label on 1,072 days (54%). This shows agreement with a fund that follows the index; it does not prove either price.

Days that differ: 2017-01-06, 2017-01-20, 2017-01-30, 2017-02-17, 2017-03-14, 2017-03-17, 2017-03-27, 2017-04-27, 2017-05-18, 2017-07-03, 2017-07-10, 2017-07-13, 2017-07-18, 2017-08-01, 2017-08-09, 2017-08-11, 2017-09-21, 2017-09-25, 2017-09-28, 2017-09-29, 2017-10-03, 2017-10-09, 2017-10-31, 2017-11-13, 2017-11-15, 2017-11-17, 2017-11-20, 2017-11-28, 2017-11-29, 2017-11-30, 2017-12-01, 2017-12-18, 2017-12-28, 2018-01-12, 2018-01-16, 2018-02-02, 2018-02-06, 2018-02-07, 2018-02-19, 2018-02-21 ...

## Not in these segments

No usable saved data: GIFT Nifty and global markets, pre-open order book, event and news history, intraday option prices, order-book depth and surveillance lists, bond yields, FII positions. Saved data could support more (sector leadership, mid-cap rotation, CPR, open interest from 2022) once each has a written definition. During-day facts (breadth, volume, VWAP, reversal) are not whole-day segments.
