# Refining all the old strategies: plan

**Written on 30 Nov 2026**, after the retest of the old strategies and **before any refined result**. The owner asked: "we need to refine all the strategies". Research only. Not yet built or run. The opening range breakout has its own plan (`ORB_REFINEMENT_PLAN.md`).

## Important limit
The retest results for **2022, 2023 and 2024 have all been seen** for these strategies. So 2024 is a weak check. The only unused data is **2025 to 2026**.

## Where each group stands (retest, per trade)
| Group | Best gain before costs | Costs are about | Versions above zero after costs |
|---|---|---|---|
| Big move (follow or fade) | 0.39% | 0.22% | 17 of 72 (9 in all three years) |
| First 30-minute rise | 0.21% | 0.22% | 0 of 1 |
| 30-minute breakout | 0.17% | 0.22% | 0 of 24 |
| Large gap fade (FIRE, E, H) | 0.16% | 0.22% | 0 of 3 |
| Small gap fade | 0.12% | 0.22% | 0 of 4 |
| Gap down buy | 0.00% | 0.22% | 0 of 1 |

All six are refined, in this order.

## Step 1. One starting version for each group, picked by rule
The version with the best average per trade after costs on **2022 and 2023 only**, with at least 200 trades. FIRE is used as its group's start because it is the owner's main strategy.

## Step 2. The same changes for every group, one at a time (2022 and 2023)
Every change uses only prices known at the moment of entry.

| Code | Change | Not possible when |
|---|---|---|
| M | Trade only with the market: buy if 60% or more of the day's stocks are above their opening price, short if 60% or more are below | |
| V | First-5-minute volume at least 2 times normal | Entry before 9:20 |
| T | Each day only the 3 signals with the highest first-5-minute volume (against normal), among signals at the same entry time or earlier | Entry before 9:20 |
| W | Stop at 1.0 times normal daily movement, replacing the version's stop | The start already has exactly this stop |
| S | Stop at 0.5 times normal daily movement | |
| H | After a gain of 0.5 times daily movement, move the stop to the entry (from the next minute) | |
| P | Only stocks priced Rs 100 or more on that day (NSE price) | |

For FIRE at 9:17, V and T cannot be used.

**Details fixed while building, before any refined result:**
- **T** takes signals in time order (same time: busiest first) and keeps the first 3 of each day. It never drops an earlier signal because of a later one.
- A filter removes signals from the old rule's own list. The list is not refilled (for example, FIRE's 4 biggest gaps).
- W and S replace only the stop. A target stays where the old rule put it.

## Step 3. One combined version for each group
A change **helps** if the average per trade after costs is better than the start in **2022 and also in 2023**, with at least 100 trades in each. All changes that help are combined (if W and S both help, the better one). Fewer than two: no combination. No other combinations are tried.

## Pass marks on 2022 and 2023 (all must be met)
1. Average per trade after costs above zero in each year, and above zero over both years at higher slippage.
2. At least 200 trades.
3. Still above zero without the best 5% of trades.
4. **With the owner's limits** (below): profit above zero over the two years.

## With the owner's limits
A second figure for every version: Rs 60,000, no borrowing, Rs 30,000 per trade, **at most 2 trades a day**, taken in the order they appear (earliest entry; at the same time, highest first-5-minute volume against normal, or the biggest gap when that is not yet known). Win rate, **monthly and yearly ROI** and the largest fall come from this. It does not size trades by a Rs 150 risk, so a loss on one trade can be larger than the planned limit.

## Then
Per group, among passing versions take the one with the smallest largest fall. Check it on 2024: above zero per trade at both slippage levels and with the owner's limits. Only versions that pass are tested **once** on 2025 to 2026 (downloaded only then), all together in one run.

## Counting luck
Up to about 50 refined versions, after 105 old ones and 9 breakout versions. **Some may look good by luck.** A version that passes everything is still only a candidate for paper trading.

## Stop rule
A group in which nothing passes is closed.
