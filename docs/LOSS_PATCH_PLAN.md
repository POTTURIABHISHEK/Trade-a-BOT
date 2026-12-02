# Loss patches: plan

**Written on 30 Nov 2026**, after `LOSS_STUDY_RESULT.md` and **before any patched result**. The owner asked to
continue mitigating and patching the losses; that message is taken as the approval to run this research test.
It uses no money and no broker.

## Important limits
- The ideas below **came from studying the 2022 and 2023 trades**, and they are tested on the same years. A good
  result there is expected to look better than real life.
- 2024 has been seen before for these groups, so it is only a weak check. 2025 and 2026 stay unopened.
- The six-group refinement closed these groups by its stop rule. This is a **new round**, opened at the owner's
  request. The earlier "failed" results stand.
- The numbers below (30 minutes, 0.2 D, 0.25 D, 0.5 D, 15 minutes, 0.2%) are fixed now and are not tuned.

## Trades
The same seven sets as the loss study: the six starting versions and "big move, only with the market" (that one was
picked after results were seen). The unpatched replay must give the published trade counts, or the run stops.

"D" is the share's normal daily price movement, from earlier days only.

## The four patches (each uses only what is known at that moment)
| Code | Patch | Loss it aims at |
|---|---|---|
| C | **Wait for the move to start.** Do not buy at the signal. Buy only if, within 30 minutes, the price goes 0.2 D our way from the old entry price. If not, no trade. | Wrong from the start |
| N | **Cut a trade that never gets going.** 30 minutes after entry, if it has never gone 0.2 D our way, sell at that minute's opening price. | Wrong from the start |
| R | **Protect part of a good gain.** After it goes 0.5 D our way, move the stop to 0.25 D in profit, from the next minute. | Reversal |
| A | **Leave when the market turns.** Every 15 minutes after entry, if the average share has moved 0.2% or more against the trade since entry, sell at that minute's opening price. | Market against |

For short trades, "buy" and "sell" are the other way round.

## Fill rules
- **C:** filled at the 0.2 D price, or at the minute's opening price if that is already beyond it (worse for us). The old
  stop and target rules are worked out from the new entry price. If the stop or target is then on the wrong side,
  there is no trade. If one minute touches both the entry price and the stop, it counts as **stopped**. Charges and
  slippage are the same as before.
- With **C**, the two-trades-a-day figure takes trades in the order they are actually filled.
- A trade is left out of a patched version if D is not known.

## Combination
A patch **helps** a set if its average per trade after costs beats the unpatched set in 2022 and also in 2023, with at
least 100 trades in each year. All patches that help a set are combined (two or more). No other combinations.

## Pass marks on 2022 and 2023 (unchanged from the refinement plan; all must be met)
1. Average per trade after costs above zero in each year, and above zero over both years at higher slippage.
2. At least 200 trades.
3. Still above zero without the best 5% of trades.
4. Profit above zero over the two years with the owner's limits (Rs 60,000, no borrowing, Rs 30,000 a trade, at most
   2 trades a day).

Passing these marks is **not** the owner's target. The target (`TARGET_SEARCH_PLAN.md`: 8% or more a month on average
and the other marks there) is shown beside each result and is not lowered.

## Then
Per set, among passing versions, the one with the smallest largest fall is checked on 2024: above zero per trade at
both slippage levels and with the owner's limits.

## Counting luck
Up to 35 new versions (28 single patches and up to 7 combinations), after more than 150 earlier ones.
**Some may look good by luck.**

## Stop rule
If nothing passes, these four patches are closed. They are not retried with other numbers.
