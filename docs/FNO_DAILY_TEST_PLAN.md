# F&O test on end-of-day prices: plan

**Written on 30 Nov 2026, before any result of this new test.** The owner asked: "test the F&O with strategies as well". Research only. No orders, no broker connection.

## What this can and cannot test
- **Can:** NIFTY and BANKNIFTY index option positions entered at a day's **closing price** and held for one or more days.
- **Cannot:** intraday F&O, stock options or futures.
- The files have **no buy and sell quotes**, and a closing price may not have been available to trade.
- The old tool's option rules were made while its results on this data were visible, so this is **not an independent proof**. It only checks them again with current costs and limits.

## Period
2022 to 2024. Trades must start and expire inside it. **2025 and 2026 are not used.**

## Strategies (rules taken from the old tool, code written again)
Weekly cycle: enter at the close of the first trading day after an expiry, for the next expiry (gap of 9 days or less), hold to expiry, settle at the index close. Strikes are listed ones: calls at or above the target, puts at or below it.

| Name | Rule |
|---|---|
| Iron condor | NIFTY: sell call and put 1.5% away, buy 3% away |
| Short strangle | NIFTY: sell call and put 1.5% away |
| Long straddle | NIFTY: buy the call and put nearest the index |
| Direction buy | NIFTY: buy the nearest call if the index closed above its 20-day average, else the put |
| V2 | NIFTY short strangle. Distance = 2.0 x India VIX x square root(days to expiry / 365); the side of the 20-day trend is 1.25 times further |
| V3 | NIFTY condor, entered when the next expiry is 1 or 2 days away. Distance = 0.95 x VIX x square root(1.5 / 365); put side x 1.15; trend side x 1.5; bought legs 1% further. Skip if VIX is above 20, or above 1.15 times its 20-day average. One position at a time |
| Selling grid | NIFTY and BANKNIFTY strangles 1%, 1.5%, 2%, 3% away; hold, or stop when the day's closing value reaches 2 or 3 times what was received; every week, or only when VIX is above its 1-year middle value (48 versions) |

A trade is skipped if a needed leg did not trade that day (no volume or no price). In all, **54 versions**.

## Costs
- Slippage: **1 index point** per leg per fill; also **2 points**.
- Brokerage Rs 10 per order (the owner's plan is not confirmed); a Rs 0 figure is also shown.
- Securities transaction tax 0.15% on option sales, and 0.15% of the value at expiry on bought legs that finish in the money. Exchange 0.03553% and SEBI 0.0001% of premium on each fill, stamp 0.003% on purchases, GST 18% on brokerage, exchange and SEBI. These are today's rates as found by search, applied to all years.

## Money figures
One lot of **today's size** (NIFTY 65, BANKNIFTY 30) in every year, so rupees show what the same points would mean today. ROI = profit of trades that **ended** in the month or year divided by Rs 60,000, not compounded.

## Pass marks (all must be met)
1. Profit above zero after costs in 2022, 2023 and 2024, and above zero in total at 2 points.
2. At least 100 trades.
3. Above zero without the best 5% of trades.
4. Largest fall of closed trades Rs 6,000 or less (trades are only valued when closed, so the real fall can be larger).

## Can the owner trade it? (shown separately)
- **Selling without bought protection:** needs more money than Rs 60,000 (rough figure used: 10% of the index value times the lot; not a broker quote). The old app's own figure was about Rs 1.95 lakh.
- **Worst possible loss of one lot** is shown against the Rs 300 limit: the whole price for bought options; the gap between strikes less the money received for condors; no limit for strangles. Margin for condors is not checked.
- Stops in the grid are checked **once a day at the close**, so real losses could be larger or earlier.

A pass means only "worth testing with intraday data and unused years".
