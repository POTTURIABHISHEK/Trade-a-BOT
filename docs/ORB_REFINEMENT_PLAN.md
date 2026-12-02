# Opening range breakout: refinement plan

**Written on 30 Nov 2026, before any refined result.** The owner then asked: "check for more gaps in the trade and we need to fix and make it a better version"; this was taken as the go-ahead for this plan (research only). The original `orb-in-1` stays recorded as **failed**.

## What the 2022 to 2023 trades showed
Counted in stop sizes (distance from entry to stop). 2024 was left out of this detailed look.

| Per trade on average | Stop sizes |
|---|---|
| Gain before any cost | 0.16 |
| Charges and assumed slippage | 0.77 |

36% of trades entered and stopped in the same minute. No group by stop size, entry time or side made money after costs. So one filter alone is unlikely to be enough: the cost share must fall **and** entries must improve.

## Step 0. Same-minute check (information only)
Run the original again, assuming that in unclear same-minute cases the price reached the stop **before** the entry, so the trade stays open. This is the **most favourable** reading, not the likely one. If it still loses, the failure does not depend on this assumption. It can never turn the failed result into a pass.

## Also measured: after a stop, does the price come back? (information only)
For each stopped trade of the original: did the price later return to the entry, or go 2 or 5 stop sizes our way before the closing time? This **uses later prices**, so it can never be a rule or a result. Added before any refined result.

## Step 1. One change at a time (tested on 2022 and 2023)
| Version | Part | Change from the original | Reason |
|---|---|---|---|
| A | Cost | Stop 25% of normal daily movement (was 10%) | Costs become a smaller share of the stop |
| B | Cost | Stop 50% of normal daily movement | The same, further |
| C | Entry | Enter at the next minute's open after a 5-minute candle (from 9:20) **closes** beyond the level, up to 11:00; skip if already more than half a stop past it | Fewer false and same-minute entries |
| D | Selection | Opening volume at least **2 times** normal (was 1) | Old tests lost least with this |
| E | Selection | Only the **5** busiest openings (was 20) | Stronger stocks only |
| F | Selection | The stock's opening gap points the same way as the trade | Old tests sometimes lost less |
| G | Market | Buy only if **60% or more** of the day's listed stocks are above their opening price at that moment; short only if 60% or more are below it | Trade with the market. Uses only prices known then |
| H | Exit | After price moves 2 stop sizes our way, move the stop to the entry price (from the next minute) | Stop a winner turning into a loser |

## Step 2. One combined version, made by a fixed rule
A change **helps** only if its average result after costs, per rupee of planned risk, is better than the original in **2022 and also in 2023**, with at least 100 trades in each year.

All changes that help are combined into version **X**. If A and B both help, X uses the one with the better two-year figure. If fewer than two help, there is no X. **At most 9 versions in total** (A to H and X). No other combinations are tried.

## Pass marks for any version on 2022 and 2023 (all must be met)
1. Profit after costs above zero in **each** year, at normal **and** higher slippage.
2. At least 200 trades over the two years.
3. Profit still above zero without the best 5% of trades.
4. Largest fall of closed trades Rs 6,000 or less.

## Step 3. Check on 2024
If several pass, take the one with the **smallest largest fall**. Run it once on 2024. It must be above zero after costs at both slippage levels, with at least 100 trades and a largest fall of Rs 6,000 or less.
**Limit:** the original's 2024 loss has been seen, so 2024 is not completely fresh. The detailed trade study did not use it.

## Step 4. Unused data
Only after a 2024 pass: download and run 2025 to 2026 **once**. A pass there means "test on paper next", not "will make money".

## Stop rule
If nothing passes, **stop refining this strategy**. Record it, and test a different idea (candidates in `STRATEGY_CANDIDATES.md`, for example rules around the day's average traded price for sideways days) with its own plan written first.

## Unchanged
Capital Rs 60,000, no borrowing, Rs 150 planned risk, Rs 30,000 per stock, 2 open, 3 new a day, the loss pauses, entry and closing times (except C's 11:00 limit), costs, data rules and the real-price Rs 100 filter.

## Reported for every version
Win rate, monthly ROI, yearly ROI, largest fall, trades, results before costs, charges, slippage, and same-minute cases. All versions are reported, including the bad ones.

## Honest limits
- Nine versions can produce a good-looking one by luck. The 2024 and 2025 to 2026 checks are what guard against it.
- Charges are still not confirmed and slippage is assumed.
- No refinement can promise a profit or a chosen win rate.
