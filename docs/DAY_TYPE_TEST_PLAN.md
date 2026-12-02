# Day-type testing: bullish days first (APPROVED by the owner, 1 Dec 2026: "approve bullish plan")

**Result (1 Dec 2026): FAILED.** 0 of 145 versions met marks 1 to 4; 2024 was not run. See `BULLISH_DAYS_RESULT.md`.

## Details fixed on 1 Dec 2026, after approval and before any result
- **A trade** means a trade actually taken: at most 2 buys a day of up to Rs 30,000 each, earliest first, as in the
  earlier old-strategy tests. Those tests did **not** simulate the Rs 300 / Rs 150 loss per trade or the Rs 900
  daily stop, and neither does this one.
- Versions that need an entry before the market data allows (marked not tradable) are left out.
- Single changes are applied after sells are removed.
- **Marks 3 and 4** use trades taken: money without the best 5% of them must be above zero.
- **Choosing:** among versions that meet marks 1 to 4 (2022-2023), the one with the most money after costs.
- **Luck check:** within each year the bullish marks are slid by a random number of trading days (at least 10,
  wrapping round to the start), with a fixed random seed. Each time the same choosing is done. The real chosen
  version must have made more than the chosen one in at least 190 of 200 (a shuffle with no choice counts as lower).
- 2024 is replayed only if a version is chosen.

Written before any strategy result was split by day type. Day list: `DAY_TYPES_2022_2024.md`.

## Rules
- **Which days:** type known before the open is **bullish** (162 days: 50 in 2022, 72 in 2023, 40 in 2024).
  The definitions stay as they are. They are not adjusted after seeing results.
- **Trades:** intraday **buys only**. Same Rs 60,000, risk limits, charges and slippage as before. No borrowing.
- **Versions:** the old intraday versions and single refinement changes already written in the code. No new
  filters in this round. Every version is counted and reported. The saved daily results do not separate buys from
  sells, so the buys are replayed.
- **Choosing:** only on bullish days of **2022 and 2023** (122 days).
- **One check:** the chosen version, unchanged, on bullish days of **2024** (40 days). These old versions' results
  for 2024 have been seen before (all days together), so this check is weaker than on a fresh year.
- **2025 and 2026 stay unopened.**

## To go on from the bullish part, all of these
1. Money made after costs in 2022 **and** in 2023.
2. Still positive with the higher slippage setting.
3. Still positive without its best 5% of trades.
4. At least 100 trades in 2022-2023 and 30 in 2024.
5. 2024 positive after costs.
6. **Luck check:** the whole choosing is repeated 200 times with the day labels moved to other dates, keeping
   them in the same blocks. The real choice must do better than at least 190 of the 200. Trying many versions
   on a small set of days finds good-looking ones by chance.

If nothing passes, the report says so and no mark is lowered.

## Shown for every result
Win rate, monthly ROI (months with no bullish day count as zero), yearly ROI, largest fall, number of trades,
and the same version on days that were not bullish.

## After this
- A bullish part that passes is **not** an approved strategy. The combined system must still meet all the marks in
  `TARGET_SEARCH_PLAN.md`, including 8% a month on average, and then practice trading.
- Order after bullish: sideways, high volatility, bearish. **Bearish (29 days) and high volatility (36 days after the 1 Dec index gap fill, only
  5 in 2023) are too few** to choose and check a strategy. They need more years of 1-minute data.
- **Reversal** is not a type known before the open. It is a warning during the day (a bullish-type day on which
  NIFTY falls 0.75% below its open): 31 of the 162 bullish days had it at some time. Any rule using it may act only
  after it happens, needs NIFTY minute or 15-minute index prices, and gets its own written rules first. **Correction, 1 Dec:** an
  earlier note said saved 15-minute NIFTY prices start in July 2022. For 2022 to at least January 2025 that file
  holds the NIFTYBEES fund's prices, not the index; no usable intraday index for those years is saved. **The bullish test above keeps all 162 days, including those that later reversed.**
- **Unclear** (296 days after the fill) fits none of the types. No strategy is planned for it.
