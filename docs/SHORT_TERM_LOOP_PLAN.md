# Short-term loop: plan (written 3 Dec 2026, before any result)

Owner (3 Dec 2026): find short-term strategies for BULLISH and for BEARISH markets, loop and fix them the F&O way,
shares and NIFTY options; then the same for intraday. Research only: nothing trades until the owner approves.
Rounds are logged in `docs/SHORT_TERM_LOOP_LOG.md` before each result; tried ideas in the context file
`docs/SHORT_TERM_LOOP_CONTEXT.md`. Tool: `tools/short_term_loop.py`.

## Periods (shares never opened after 2021 by short-term research; options as F&O)

- Shares: find 2017-2021; confirm 2022-24; portfolio scored on 2017-2024; **final 2025 - 27 Nov 2026 ONCE.**
- NIFTY options (real end-of-day prices exist from 2022): find 2022-23, confirm 2024, final 2025-26 once. The
  F&O work has used 2025-26 for spreads held to EXPIRY; the short-term option trades here leave BEFORE expiry, a
  different trade in the same months: weaker evidence, reported as such.

## Prices

- Shares: NSE daily files. Splits and bonuses are handled without a corporate-action list: every day's return is
  close / NSE's previous close (NSE adjusts the previous close on the ex-date), and all prices of a day are put on
  that chained scale. Dividends are ignored (small).
- Options: real close of each contract on the entry day and the exit day.
- A signal uses a day's CLOSE; shares are bought at the NEXT day's open; options are entered at the signal day's
  close (as F&O at 15:05-15:30).

## The day split (as F&O): known at the signal day's close

Bullish / bearish / flat DAY (NIFTY move: down 1%+, down, up, up 1%+), NIFTY above / below its 50-day average,
VIX (under 15, 15-20, 20+), breadth (share of the 200 shares above their 50-day average: under 40%, 40-60%, 60%+).
Share facts: the share's day move, above / below its 20-day average, 20-day return (top / bottom fifth of the 200),
fall from its 20-day high (under 2%, 2-5%, 5-10%, 10%+), money traded vs its 20-day average (under 1x, 1-2x, 2x+).
Each fact alone and every pair: a BULLISH strategy is a cell whose situation has a bullish day or trend, a BEARISH
strategy one with a bearish day or trend; both are reported separately.

## Trade shapes

- Shares (buy only: Indian cash shares cannot be held short overnight): hold up to 1, 3, 5 or 10 days; target
  none / 2% / 4%; stop none / 5% / 8% (a gap through the stop exits at the open; stop first when both could fire).
- NIFTY options, bullish -> sell a put spread, bearish -> sell a call spread (F&O shapes): sold strike 1%, 2%, 3%
  from NIFTY, wing 200 or 400, nearest expiry with 2+ trading days left; out after 1, 2 or 3 days at the real close.

## Costs (ASSUMPTIONS where Kotak's delivery charges are not confirmed)

- Shares delivery: brokerage Rs 20 an order (assumed, not confirmed), STT 0.1% each side, exchange 0.00297%, SEBI,
  stamp 0.015% on buying, DP Rs 20 a sale, GST 18%. Slippage base 0.05% a side, stress 0.10%.
- Options: as F&O (Rs 10 an order, STT 0.1% on sales, ...); slippage base 1 point a leg, stress 2.

## Business rules and pass marks (the F&O ones)

Rs 1.5 lakh. Shares: at most 5 holdings of Rs 30,000 (no borrowing). Options: 1 lot (65), all open spreads within
Rs 1.5 lakh. No trade may lose more than Rs 31,500; no new trade after a -20% month.
Pass, on the scored period AND the final period: 90%+ won; worst month -20% or better; drawdown 30% or less; every
year profitable; profit at stress costs; 100+ trades; **ROI a month above F&O round W1's (5.56% on 2022-24, 6.59%
on 2025-26)**. Results below the ROI mark that meet every other mark are reported as "safe but below F&O".

Cells: kept if 30+ trades and 90%+ won with profit at base and stress in the find years, and again 90%+ won and
profit (10+ trades) in the confirm years. Portfolio: kept cells, best return on capital first.

## The loop

Each round's change is written in the log BEFORE its result, from what failed (worst months, losing years, which
cells broke). The final period opens once a round, only for a portfolio that passes. The loop stops when one
passes, or when a round adds nothing new; the honest ceiling is then reported.
