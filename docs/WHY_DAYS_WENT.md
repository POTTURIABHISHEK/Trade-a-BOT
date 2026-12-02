# Why the days went the way they did, 2017 to 2024

Made by `tools/explain_days.py`; definitions are at the top of that file. **No cause is invented. No profit figure.** Every day is in `data/quality_results/day_book_2017_2024.csv`.

## 1. What is kept

| Status | Days | Share |
|---|---|---|
| matched | 501 | 25% |
| not matched | 767 | 39% |
| no call | 707 | 36% |

"Matched" is kept as a record. **It is not a proven set:** direction calls matched as often as random guessing (`DAY_LABEL_SCORECARD.md`).

## 2. HOW the days moved (read after the day; it cannot predict that day)

| Status | Days | Decided at the open | Made during the day | Opening gap reversed | Ended flat |
|---|---|---|---|---|---|
| matched | 501 | 84 (17%) | 202 (40%) | 40 (8%) | 175 (35%) |
| not matched | 767 | 144 (19%) | 383 (50%) | 80 (10%) | 160 (21%) |
| no call | 707 | 120 (17%) | 330 (47%) | 53 (7%) | 204 (29%) |

| NIFTY ended | Days | most shares rose | most shares fell | shares were split | index went against most shares |
|---|---|---|---|---|---|
| bullish | 809 | 445 (55%) | 0 (0%) | 353 (44%) | 11 (1%) |
| bearish | 627 | 0 (0%) | 330 (53%) | 289 (46%) | 8 (1%) |
| sideways | 539 | 80 (15%) | 37 (7%) | 422 (78%) | 0 (0%) |

## 3. WHY: is any earlier fact particular to the missed days?

### A. We said sideways, but the day moved

2017-2021: 267 moved, 95 stayed flat; 2022-2024: 149 moved, 67 stayed flat

| Known | Fact | 2017-2021: on moved / on stayed flat | 2022-2024: on moved / on stayed flat | 2017-2021: chance of 'moved' with / without | 2022-2024: chance with / without | Particular? |
|---|---|---|---|---|---|---|
| before the open | Came after a weekend or holiday | 27% / 15% | 30% / 25% | 84% / 71% | 72% / 68% | no |
| before the open | Previous day had a wide range | 12% / 14% | 10% / 7% | 71% / 74% | 75% / 68% | no |
| before the open | Previous day had a narrow range | 19% / 17% | 20% / 21% | 76% / 73% | 68% / 69% | no |
| before the open | NIFTY moved 1% or more the previous day | 21% / 16% | 19% / 10% | 79% / 73% | 80% / 67% | no |
| before the open | Price was stretched far from its 20-day average | 12% / 15% | 19% / 25% | 70% / 74% | 63% / 71% | no |
| before the open | India VIX was high or extreme | 14% / 10% | 24% / 22% | 81% / 75% | 71% / 68% | no |
| before the open | India VIX rose 5% or more the previous day | 9% / 8% | 11% / 10% | 76% / 74% | 70% / 69% | no |
| before the open | Most shares moved one way the previous day | 46% / 38% | 42% / 46% | 77% / 71% | 67% / 70% | no |
| at 9:15 | NIFTY opened 0.5% or more up or down | 24% / 9% | 33% / 9% | 88% / 70% | 89% / 62% | **yes** |
| at 9:15 | 65% or more of large shares opened the same way | 73% / 65% | 80% / 72% | 76% / 68% | 71% / 61% | no |

### B. Big-swing days we did not flag

2017-2021: 220 big swing, 875 ordinary; 2022-2024: 142 big swing, 561 ordinary

| Known | Fact | 2017-2021: on big swing / on ordinary | 2022-2024: on big swing / on ordinary | 2017-2021: chance of 'big swing' with / without | 2022-2024: chance with / without | Particular? |
|---|---|---|---|---|---|---|
| before the open | Came after a weekend or holiday | 33% / 21% | 25% / 25% | 28% / 18% | 20% / 20% | no |
| before the open | Previous day had a wide range | 18% / 9% | 16% / 11% | 32% / 19% | 27% / 19% | no |
| before the open | Previous day had a narrow range | 15% / 16% | 16% / 18% | 19% / 20% | 19% / 21% | no |
| before the open | NIFTY moved 1% or more the previous day | 27% / 14% | 27% / 15% | 33% / 18% | 31% / 18% | **yes** |
| before the open | Price was stretched far from its 20-day average | 33% / 40% | 35% / 37% | 17% / 22% | 19% / 21% | no |
| before the open | India VIX was high or extreme | 22% / 19% | 43% / 19% | 26% / 23% | 37% / 15% | no |
| before the open | India VIX rose 5% or more the previous day | 12% / 8% | 15% / 9% | 27% / 19% | 30% / 19% | no |
| before the open | Most shares moved one way the previous day | 50% / 43% | 53% / 43% | 23% / 18% | 24% / 17% | no |
| at 9:15 | NIFTY opened 0.5% or more up or down | 37% / 18% | 27% / 23% | 34% / 16% | 23% / 19% | no |
| at 9:15 | 65% or more of large shares opened the same way | 79% / 75% | 77% / 77% | 21% / 17% | 20% / 20% | no |

## 4. What is accepted

**2 facts passed** on these two new questions.
- A. We said sideways, but the day moved: *NIFTY opened 0.5% or more up or down* (at 9:15) goes with these days. 2017-2021 88% with it against 70% without; 2022-2024 89% against 62%.
- B. Big-swing days we did not flag: *NIFTY moved 1% or more the previous day* (before the open) goes with these days. 2017-2021 33% with it against 18% without; 2022-2024 31% against 18%.

### Follow-up, added after seeing the result

**Fact A** is partly inside the answer: the day's move is counted from the previous close, so it includes the gap. Sideways-labelled days, moved 0.25% or more **from the open** to the close:

| Years | With a 0.5%+ opening gap | Without |
|---|---|---|
| 2017-2021 | 54 of 74 (73%) | 198 of 288 (69%) |
| 2022-2024 | 37 of 55 (67%) | 100 of 161 (62%) |

**Fact B** as a warning, on days not already flagged high volatility:

| Years | Days it warns | ...really a big swing | Big-swing days it catches |
|---|---|---|---|
| 2017-2021 | 183 | 60 (33%) | 60 of 220 (27%) |
| 2022-2024 | 123 | 38 (31%) | 38 of 142 (27%) |

Bullish and bearish reversals were tested earlier (`DAY_TYPE_CROSS_CHECK.md`): only a weak opening passed, and prices did not fall more than usual after the open.

## 5. What stays unexplained

For every day the **cause** is recorded as not known: news, events, global markets and large investors' flows are not in the saved project data. A fact that passes goes together with such days; it is not a proven cause, and one day with the fact may behave normally.

## Limits

- 20 more questions were asked on years already used; one can pass by luck.
- NIFTY's saved open, high and low were not checked against NSE's index files.
