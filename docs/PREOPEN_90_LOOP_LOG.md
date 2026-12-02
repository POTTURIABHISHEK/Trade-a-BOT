# Pre-open day nature: loop log (development, 2018-2024 walk-forward)

Made by `tools/preopen_loop.py`. Plan: `docs/PREOPEN_90_PLAN.md`. Each test year is predicted by a model trained only on earlier years. 2025-26 not used here.

Reference: random guessing with the real mix = 35%; always saying the most common type = 42%. Earlier labels (scorecard) = 34% on the days they called.

| Round | All days right | Surest 10% | Surest 30% | Surest 50% | Largest share of days at 90%+ |
|---|---|---|---|---|---|
| R0 gap rule | **51.8%** | 47% | 49% | 54% | 0% |
| R1 gap + noise ceiling | **53.7%** | 82% | 73% | 65% | 2% |
| R2 logistic, pre-open only | **52.4%** | 76% | 70% | 64% | 0% |
| R3 logistic, + price history | **52.0%** | 73% | 68% | 61% | 0% |
| R4 logistic, + other indices | **51.8%** | 72% | 66% | 61% | 0% |
| R5 logistic, + VIX | **51.9%** | 71% | 68% | 62% | 0% |
| R6 logistic, + breadth | **52.2%** | 70% | 68% | 62% | 2% |
| R7 logistic, + calendar (all inputs) | **51.7%** | 69% | 67% | 63% | 1% |
| R8 logistic all, stronger shrink | **52.4%** | 75% | 71% | 63% | 0% |
| R9 boosted trees, pre-open only | **50.8%** | 75% | 64% | 60% | 2% |
| R10 boosted trees, all inputs | **52.5%** | 68% | 66% | 62% | 1% |
| R11 boosted trees all, deeper/slower | **51.1%** | 64% | 62% | 60% | 0% |
| R12 blend: logistic + boosted + gap-noise | **53.5%** | 81% | 71% | 65% | 1% |

**Best development round: R1 gap + noise ceiling = 53.7% of all days right.** Target 90%: not reached.

## Best round by year

| Year | Right |
|---|---|
| 2018 | 52% |
| 2019 | 52% |
| 2020 | 63% |
| 2021 | 52% |
| 2022 | 57% |
| 2023 | 55% |
| 2024 | 45% |

## Edge cases, every round (share right, days)

| Round | Monday or after a holiday | gap under 0.1% | gap 2% or more | VIX above 25 | year 2020 | day after a 2% NIFTY move | saved open = previous close |
|---|---|---|---|---|---|---|---|
| R0 gap rule | 57% (366) | 31% (310) | 89% (35) | 65% (125) | 64% (250) | 63% (89) | 23% (31) |
| R1 gap + noise ceiling | 58% (366) | 40% (310) | 89% (35) | 66% (125) | 63% (250) | 64% (89) | 45% (31) |
| R2 logistic, pre-open only | 61% (366) | 33% (310) | 86% (35) | 66% (125) | 63% (250) | 63% (89) | 35% (31) |
| R3 logistic, + price history | 60% (366) | 40% (310) | 80% (35) | 58% (125) | 57% (250) | 55% (89) | 29% (31) |
| R4 logistic, + other indices | 59% (366) | 40% (310) | 80% (35) | 58% (125) | 59% (250) | 56% (89) | 35% (31) |
| R5 logistic, + VIX | 59% (366) | 40% (310) | 80% (35) | 59% (125) | 57% (250) | 53% (89) | 32% (31) |
| R6 logistic, + breadth | 59% (366) | 42% (310) | 80% (35) | 61% (125) | 58% (250) | 54% (89) | 35% (31) |
| R7 logistic, + calendar (all inputs) | 59% (366) | 42% (310) | 80% (35) | 62% (125) | 58% (250) | 53% (89) | 42% (31) |
| R8 logistic all, stronger shrink | 58% (366) | 40% (310) | 89% (35) | 65% (125) | 61% (250) | 62% (89) | 29% (31) |
| R9 boosted trees, pre-open only | 59% (366) | 37% (310) | 83% (35) | 63% (125) | 61% (250) | 58% (89) | 39% (31) |
| R10 boosted trees, all inputs | 61% (366) | 38% (310) | 86% (35) | 64% (125) | 62% (250) | 57% (89) | 29% (31) |
| R11 boosted trees all, deeper/slower | 59% (366) | 38% (310) | 86% (35) | 63% (125) | 59% (250) | 53% (89) | 26% (31) |
| R12 blend: logistic + boosted + gap-noise | 60% (366) | 42% (310) | 89% (35) | 66% (125) | 64% (250) | 63% (89) | 39% (31) |
