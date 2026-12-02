# Day labels: scorecard, 2017 to 2024

Made by `tools/score_day_labels.py`; definitions are at the top of that file. Labels were given **before** each day; the real nature is read **after** it. No profit figure. 2025 and 2026 are not used.

## 1. How often was a direction call right?

- A direction call (bullish, bearish or sideways) was made on **1,091 of 1,975 days (55%)**. On the rest the label was unclear or high volatility.
- **Right: 369 of 1,091 (34%).**
- Random guessing with the same number of each label: **34%**.
- Always naming the single most common real type on those days: **41%** (this one uses hindsight to pick which type).

| Year | Calls | Right | Random guessing |
|---|---|---|---|
| 2017 | 147 | 29% | 37% |
| 2018 | 152 | 41% | 35% |
| 2019 | 145 | 30% | 29% |
| 2020 | 102 | 36% | 34% |
| 2021 | 138 | 31% | 36% |
| 2022 | 102 | 28% | 32% |
| 2023 | 155 | 40% | 35% |
| 2024 | 150 | 33% | 33% |

## 2. When we said it, was it so?

| We said | Days | It really was that | Share of ALL days that really were that |
|---|---|---|---|
| bullish | 446 | 177 (40%) | 41% |
| bearish | 67 | 30 (45%) | 32% |
| sideways | 578 | 162 (28%) | 27% |

## 3. What did we miss? Real days, and what we had called them

| The day really was | Real days | We had said it | We said bullish | We said bearish | We said sideways | We said high volatility | We said unclear |
|---|---|---|---|---|---|---|---|
| bullish | 809 | **22%** | 177 (22%) | 30 (4%) | 242 (30%) | 90 (11%) | 270 (33%) |
| bearish | 627 | **5%** | 128 (20%) | 30 (5%) | 174 (28%) | 62 (10%) | 233 (37%) |
| sideways | 539 | **30%** | 141 (26%) | 7 (1%) | 162 (30%) | 25 (5%) | 204 (38%) |

## 4. Big-swing days (a separate question: how much it moved)

- We flagged **high volatility** on 177 days; **132 (75%)** were really in the top quarter for swing. By chance it would be about 25%.
- There were **494** real big-swing days. We flagged **132 (27%)** and missed **362**.
- Missed big-swing days had been called: unclear 148, sideways 117, bullish 62, bearish 35
- Real big-swing days by direction: bearish 243, bullish 204, sideways 47

## 5. Reversal days (a third question: the path)

**94** days went 0.75% or more to one side of the open and closed on the other side. No label given before the day can name them. How often each label's days turned out so:

| Label given before | Days | Were reversal days |
|---|---|---|
| bullish | 446 | 11 (2%) |
| bearish | 67 | 7 (10%) |
| sideways | 578 | 15 (3%) |
| high volatility | 177 | 36 (20%) |
| unclear | 707 | 25 (4%) |

## 6. Why were days "unclear"?

| Reason | Days | Share of unclear days |
|---|---|---|
| in between: too uneven for a trend, too directed for sideways | 313 | 44% |
| going nowhere now, but the two averages are still far apart | 231 | 33% |
| one single day made most of the move | 73 | 10% |
| a fairly straight move, but price and the two averages disagree | 55 | 8% |
| not enough price history yet | 35 | 5% |

## 7. How many real days answer more than one question

| The day really was | All | ...also a big swing | ...also a reversal |
|---|---|---|---|
| bullish | 809 | 204 (25%) | 55 (7%) |
| bearish | 627 | 243 (39%) | 27 (4%) |
| sideways | 539 | 47 (9%) | 12 (2%) |

## Limits

- The 0.25% and 0.75% limits and the top-quarter rule are choices. Other limits would change the figures.
- The reversal path is read from daily open, high, low and close; the time of the turn is unknown.
- The saved NIFTY open and high/low were not checked against NSE's index files.
