# Day labels, three ways, 2017 to 2024

Made by `tools/label_days_three_ways.py`. **Description only: no trading rule uses it, and there is no profit figure.** 2025 and 2026 are not used.

| Question | What the label can say before the open |
|---|---|
| Direction today | **Not known.** The old calls matched no more often than random guessing |
| Past trend | bullish / bearish / sideways / unclear (a description of earlier days) |
| Size | **strong** warning, **take care**, or none |
| Path (a turn during the day) | Not known before the day |

## The size warning, old and new

| Warning used | Days warned | ...really a big swing | Big-swing days caught |
|---|---|---|---|
| Old: strong only | 177 | 132 (75%) | 132 of 494 (27%) |
| Take care only | 306 | 98 (32%) | 98 of 494 (20%) |
| New: strong or take care | 483 | 230 (48%) | 230 of 494 (47%) |

On any day, a big swing came 25% of the time.

## New warning by year

| Year | Days | Big-swing days | Warned | ...really a big swing | Caught | On any day that year |
|---|---|---|---|---|---|---|
| 2017 | 248 | 16 | 23 | 13% | 19% | 6% |
| 2018 | 246 | 45 | 41 | 32% | 29% | 18% |
| 2019 | 244 | 60 | 56 | 34% | 32% | 25% |
| 2020 | 250 | 120 | 138 | 70% | 80% | 48% |
| 2021 | 248 | 88 | 66 | 58% | 43% | 35% |
| 2022 | 248 | 86 | 86 | 49% | 49% | 35% |
| 2023 | 245 | 19 | 28 | 25% | 37% | 8% |
| 2024 | 246 | 60 | 45 | 27% | 20% | 24% |
| All but 2020 | 1725 | 374 | 345 | 39% | 36% | 22% |

## Limits

- The take-care clue was found on these years, so these figures are **not** a test on new days.
- Catching more big swings also brings more false warnings.
- NIFTY's saved high and low were not checked against NSE's index files.
