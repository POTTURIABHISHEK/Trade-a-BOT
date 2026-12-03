# Trading automation plan (3 Dec 2026)

Owner (3 Dec 2026): "in long term it is not doing trading it is just showing the stocks. Any segment we built
here needs to trade, so execute it for taking trades and planning trades."

## 1. What was wrong

The long-term paper trader (`long_term/paper_long_term.py`) was built on 2 Dec, but it only ran when
**Long Term Paper Trading.bat** was double-clicked. Nobody did, so:

- the NSE daily files for 30 Nov, 1 Dec and 2 Dec were never downloaded;
- the first paper buys (at the 30 Nov month-end close) were never booked;
- the Long term page kept saying "Waiting" and showed only the share list.

## 2. What changes (paper only, the rule itself does not change)

| Part | Change |
|---|---|
| Running | The dashboard runs the long-term paper trader by itself: once when it starts, then every weekday after 19:15 India time (NSE's files are out by then). It downloads the missing NSE daily files first, then books the paper buys and sells. Progress goes to `data/long_term/paper/run_state.json`. |
| Button | **Run paper trading now** on the Long term page does the same at once. One run at a time. |
| Plan | The page shows the paper plan: the next decision day (last trading day of the month), which held shares are due to be sold then, and the shares the rule would buy if the month ended on the newest saved day, with whole shares each slot's money buys. |
| Tickets | Each paper position shows the whole number of shares its money buys at the buy price (the paper record itself keeps exact money, as the backtest did). |
| Stop switch | Unchanged: with Stop on, no new paper buy is made; held shares are still sold on time. |

The rule is unchanged (momentum top 10, skip yearly swing over 60%, hold 6 months, 0.3% cost each way). The
ledger rows already written are never changed.

## 3. Every segment: can it trade, and what is needed

| Segment | Trading now | Why / what is needed |
|---|---|---|
| Long term | **Paper, automatic** (this plan) | Judge after the paper period; real money needs section 4. |
| F&O | **Paper**, by Live Paper Day each market day | It needs the Kotak key typed in its window each morning (the key is never saved, by design), so it cannot start by itself without you. **Install Morning Start.bat** opens it at 09:20. |
| Intraday (shares and options) | No | No intraday system has passed (docs/INTRADAY_LOOP_FINAL.md, 3 Dec 2026: shares 0 of 7,008 cells; the option mornings failed 2025-26). Trading an untested rule would be guessing. Needs a rule that passes, then a paper period. |
| Short term (swing) | No | 0 of 6 rules met the target (docs/SHORT_TERM_RESULT.md). Same as intraday. |
| IPO | No orders | IPO applications go through the bank (ASBA/UPI); the tool scores and says APPLY or AVOID only. |

## 4. Before any real money (not built now, on purpose)

Real orders need all of these, in this order. None is done by this plan.

1. The paper period passes for that segment (F&O: the paper month to 7 Dec and on; long term: plan section 13).
2. The owner decides the money limits that apply (`config/risk_limits.toml` was written for intraday shares and
   does not match the F&O or long-term paper systems).
3. `src/abhi_trader/execution/kotak_orders.py` is built against Kotak's order service and checked on Kotak's own
   test or with the smallest real order, by the owner; `order_manager.py` today refuses every broker except the
   pretend one.
4. Broker reconciliation (`reconcile_with_broker.py`) runs before and after each order day.
5. The owner switches real orders on in writing (a setting the code reads), per segment, and can switch them off
   with the Stop switch at any time.

Until then the tool never sends an order to Kotak. Claude does not place trades; real orders are always the
owner's.

## 5. Checks

- Unit tests: the runner (one run at a time, state file), the every-evening schedule (weekdays only, once a day,
  after 19:15), the plan (due sells, preview picks, whole shares), the dashboard route (login needed).
- A real run on 3 Dec 2026: downloads 30 Nov to 2 Dec, books the 30 Nov buys.
