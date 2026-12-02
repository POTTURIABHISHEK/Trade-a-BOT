# Loss study: why the trades lost (2022 to 2023)

How it was done: `LOSS_STUDY_PLAN.md`, written first. **This explains past trades; it does not prove that any fix works.** 2025 and 2026 were not opened. Every group's trade count matched the published result.

## 1. Before and after costs

| Group | Trades | Win rate before costs | Win rate after costs | Average trade before costs | Average trade after costs |
|---|---|---|---|---|---|
| big move | 454 | 55% | 50% | +0.486% | +0.270% |
| first 30-minute rise | 164 | 43% | 41% | +0.184% | -0.032% |
| 30-minute breakout | 4,346 | 48% | 43% | +0.155% | -0.061% |
| large gap fade | 473 | 50% | 48% | +0.094% | -0.121% |
| small gap fade | 4,077 | 44% | 40% | +0.149% | -0.067% |
| gap down | 781 | 40% | 36% | -0.005% | -0.221% |
| big move (lead: with the market) | 168 | 60% | 53% | +0.858% | +0.643% |

## 2. Why the losing trades lost

Each cell: share of the group's losing trades, then (share of all the money lost).

| Group | Losing trades | Costs ate the gain | Reversal | Small gain, then lost | Wrong from the start |
|---|---|---|---|---|---|
| big move | 229 | 11% (1%) | 23% (23%) | 24% (21%) | 42% (56%) |
| first 30-minute rise | 96 | 3% (0%) | 33% (30%) | 30% (33%) | 33% (37%) |
| 30-minute breakout | 2,494 | 9% (1%) | 7% (7%) | 29% (29%) | 55% (64%) |
| large gap fade | 248 | 5% (0%) | 3% (5%) | 21% (27%) | 71% (68%) |
| small gap fade | 2,452 | 7% (1%) | 4% (4%) | 24% (24%) | 64% (71%) |
| gap down | 503 | 7% (0%) | 7% (8%) | 26% (24%) | 60% (67%) |
| big move (lead: with the market) | 79 | 14% (1%) | 20% (21%) | 28% (23%) | 38% (55%) |

## 3. Stops and the market

| Group | Losers ended by a stop | ...of those, price came back past entry | ...of those, 15:15 was better than entry | Losers with the market against | Winners with the market against |
|---|---|---|---|---|---|
| big move | 0% | - | - | 38% | 21% |
| first 30-minute rise | 0% | - | - | 31% | 19% |
| 30-minute breakout | 50% | 22% | 12% | 36% | 19% |
| large gap fade | 33% | 30% | 12% | 41% | 20% |
| small gap fade | 64% | 44% | 22% | 41% | 22% |
| gap down | 0% | - | - | 46% | 16% |
| big move (lead: with the market) | 0% | - | - | 34% | 11% |

## 4. What a fix would also do to winners

| Group | Winners that first went 0.25 D against | Winners that first went 0.5 D against | Trades that went 0.5 D our way | ...of those, still won |
|---|---|---|---|---|
| big move | 44% | 17% | 256 | 76% |
| first 30-minute rise | 51% | 16% | 96 | 65% |
| 30-minute breakout | 23% | 3% | 1,423 | 85% |
| large gap fade | 24% | 10% | 163 | 94% |
| small gap fade | 16% | 2% | 1,021 | 88% |
| gap down | 27% | 5% | 230 | 83% |
| big move (lead: with the market) | 52% | 22% | 96 | 80% |

("Went against" counts any time while held, up to the minute before the exit.)

## 5. Repeated weak spots known before entry

**9 of 78 spots** met the written rule. Some will do so by luck, and the same trades can sit in several spots. The lead group is part of the big move group.

| Group | Weak spot | 2022 trades | 2022 average | 2022 others | 2023 trades | 2023 average | 2023 others |
|---|---|---|---|---|---|---|---|
| 30-minute breakout | Direction: buy | 917 | -0.210% | +0.038% | 1392 | -0.087% | +0.015% |
| 30-minute breakout | Market at entry: against us | 290 | -0.460% | -0.020% | 344 | -0.250% | -0.007% |
| large gap fade | Market at entry: against us | 69 | -0.591% | -0.302% | 78 | -0.080% | +0.148% |
| large gap fade | Already moved our way before entry: moved the other way | 68 | -0.896% | -0.146% | 112 | -0.235% | +0.303% |
| small gap fade | Weekday: Tuesday | 509 | -0.306% | -0.088% | 162 | -0.019% | +0.088% |
| gap down | Already moved our way before entry: moved the other way | 152 | -0.911% | -0.118% | 101 | -0.242% | +0.182% |
| gap down | Weekday: Friday | 55 | -0.798% | -0.304% | 62 | -0.175% | +0.086% |
| gap down | Weekday: Monday | 212 | -0.581% | -0.195% | 76 | -0.160% | +0.099% |
| gap down | Weekday: Thursday | 97 | -0.726% | -0.270% | 56 | -0.053% | +0.048% |
