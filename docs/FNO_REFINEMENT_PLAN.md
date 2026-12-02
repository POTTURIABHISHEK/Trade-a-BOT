# Refining the F&O strategies: plan

**Written on 30 Nov 2026, before any refined F&O result.** The owner asked to find where the losses come from and refine F&O. Daily closing prices only, research only.

## What is refined, and what is not
- **Refined:** the iron condor and V3. Both have a limited worst loss.
- **Not refined:** strangles and V2 (no limit on a loss, and more money than the owner has); direction buy and long straddle (falls far beyond the capital).

## Where the losses came from (2022 and 2023 only)
| | Iron condor | V3 |
|---|---|---|
| Win rate | 76% | 83% |
| Average win / average loss | Rs 2,147 / Rs 7,311 | Rs 774 / Rs 3,796 |
| Worst 10% of trades | Rs -117,607 | Rs -51,338 |
| Result after costs | Rs -8,000 | Rs +234 |

Iron condor: before any cost Rs +24,365; slippage Rs -26,520; charges and taxes Rs -5,845. Weeks in which the index moved under 1.5% all won; weeks with a bigger move lost Rs 149,804. **That move is only known afterwards.** No condition known at entry (VIX, the earlier 5-day move, money received) was clearly good in both years.

## Changes, one at a time, for both strategies
| Code | Change |
|---|---|
| N | Bought legs 100 points beyond the sold legs (smaller worst loss) |
| O | Sold legs further away: condor 2% and bought 3.5%; V3 distance 1.25 instead of 0.95 (V3's bought legs stay 1% further) |
| R | Enter only if the money received is at least 15% of the gap between the strikes |
| Q | Skip if the index moved 2% or more over the previous 5 days |
| S | Leave at a day's close if closing would cost 2 times what was received, or more |
| T | Leave at a day's close once closing costs half of what was received, or less |
| E | Leave at the close of the last trading day before expiry |

For N and O together, N sets the bought legs. V3 keeps waiting until its old expiry before a new entry, even if it left early. Early exits pay slippage and charges again. With a two-day trade, some changes may rarely act.

A change **helps** if the average per trade after costs beats the starting version in 2022 **and** 2023, with at least 25 trades in each. All helpful changes are combined into one version per strategy (at least two needed). **At most 18 versions, including the 2 starting ones.** Nothing else is tried.

## Pass marks on 2022 and 2023
Profit above zero in each year; above zero in total with 2 points slippage; at least 60 trades; above zero without the best 5%; largest fall of closed trades Rs 6,000 or less.

## Check on 2024
Per strategy, the passing version with the smallest largest fall. It must be above zero at both slippage levels with a largest fall of Rs 6,000 or less. Only then is 2024 read. **It is a weak check:** the starting versions' 2024 results have been seen. 2025 and 2026 stay unused.

## Limits that no change here removes
A pass would still not be tradable until the worst possible loss of a position fits the owner's risk limit (or the owner changes the limit), margin is confirmed, and it is tested with minute prices and buy and sell quotes.
