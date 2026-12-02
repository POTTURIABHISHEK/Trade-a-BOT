# The 9:45 check: rules (written 1 Dec 2026, before any result)

The owner said "start 9:45 check". **Question:** using only what happened before 9:45, can we tell how the rest of
the day will go? This is a prediction study: no strategy, profit, win rate of trades or ROI.

## Data and years
- Saved 1-minute prices of the downloaded shares. **Not the NIFTY index** (no usable intraday index is saved).
- **Find:** 2022 and 2023. **Check:** 2024, only for what passes. 2025 and 2026 stay unopened.
- These years have been used in earlier work; no result of this question has been seen.
- A day needs at least 150 shares with 25 or more minute prices before 9:45.

## The answer (only from 9:45 on)
For each share: from the price at 9:45 (first minute from 9:45, within 5 minutes) to the price at 15:15 (first minute
from 15:15; if none, the last price). The day's answer is the **middle share's move**.
**up:** +0.25% or more. **down:** -0.25% or less. **flat:** between. Nothing before 9:45 counts.

## The facts at 9:45 (minutes before 9:45 only; fixed)
"Broad" means 65% or more of shares.

| Code | Fact | "Says up" | "Says down" |
|---|---|---|---|
| A | Shares above their own 9:15 open | broad | 35% or fewer |
| B | Shares above the previous close | broad | 35% or fewer |
| C | Middle share's move from open to 9:45 | +0.25% or more | -0.25% or less |
| D | Early move is holding: C, and the middle share sits in the upper third (up) or lower third (down) of its range so far | up and holding | down and holding |
| E1 | Middle gap 0.25%+ and C goes the same way (gap kept going) | gap up, still up | gap down, still down |
| E2 | Middle gap 0.25%+ and C goes against it (gap turned) | gap down, recovered | gap up, fell |
| F | Shares above their own VWAP (average traded price) so far | broad | 35% or fewer |
| G | Busy and moving: middle first-30-minute volume is 1.5 times normal or more, with C | busy and up | busy and down |
| H | A, B, C and F all agree | all up | all down |

That is **18 questions** (9 facts, two directions).

## Pass marks
For a group (for example "A says up"), compare how often the rest of the day ended **the way it says** with how often
**all days** ended that way. A clearly *opposite* result also counts, as a "turn-back" signal; its direction is set
by 2022-2023 and may not change in 2024.

| | Find (2022-2023) | Check (2024) |
|---|---|---|
| Difference from all days | 8 points or more | same side, 5 points or more |
| Same side in | 2022 and 2023 | - |
| Days in the group | 60 or more | 25 or more |
| Average rest-of-day move | same side as the finding | same side |
| Luck check | beats 990 of 1,000 | - |

**Luck check:** within each year the facts are slid against the answers by a random number of days (at least 10,
wrapping round), fixed seed. The real difference, either way, must be larger than in 990 slides.

## After the result
- A pass is **not** a strategy. Costs for a Rs 30,000 intraday round trip with the test's slippage are about
  **0.22%**, so the average move in the signal's direction is shown next to that figure. A single share behaves
  differently from the middle share.
- Using a passed fact in a trade needs its own written plan. It would reuse these years, so practice trading would
  still be needed.
- If nothing passes, that is the result. No mark is lowered.
