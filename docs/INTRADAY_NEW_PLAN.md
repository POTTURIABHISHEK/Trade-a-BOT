# Intraday, part 2: five NEW strategy families (plan, 3 Dec 2026, before any result)

Owner (3 Dec 2026): the old strategies do not work, so find new ones from the gaps in what was tested, at least
5, in a loop (loop and context engineering), so that trades can be made. Research only until the owner approves.
Log: `docs/INTRADAY_LOOP_LOG.md` (part 2). Context: `docs/INTRADAY_LOOP_CONTEXT.md`. Tool: `tools/intraday_new.py`.

## What was never tested here (the gaps)

1. **N1 OI walls (options).** The open interest (OI) in the options file was never used. The strike with the
   most put OI below NIFTY and the most call OI above it ("walls", from the previous day) are where sellers defend.
   Sell the put spread / call spread / condor AT or beyond the walls at the open; out at the close (expiry day:
   settled). Real daily option prices.
2. **N2 put-call ratio (options).** Previous day's put OI / call OI of the nearest expiry as a situation (under
   0.8, 0.8-1.2, over 1.2), with N1's shapes and the IN shapes (0.5-2% from the open).
3. **N3 intraday momentum, NIFTYBEES** (real 15-minute prices): the move from the previous close to 9:45 or
   10:15 predicts the last hour (published for US index ETFs; never tested on NIFTY here). Enter at 14:15 or
   14:45, follow or fade, stop none / 0.3%, out at the 15:15 bar's close.
4. **N4 VWAP stretch, 52 large shares** (15-minute): at 10:15, 11:15 or 12:15 a share stretched 1, 1.5 or 2
   daily-movement units (14-day) from its VWAP is faded back to the VWAP (target = VWAP then), stop 0.5 unit or
   none, out 15:15. Shorting allowed (intraday).
5. **N5 relative strength vs NIFTY, 52 large shares** (15-minute): at 10:15 or 11:15 the 3 shares furthest above
   and below NIFTYBEES (move from the previous close), continue or fade, target 0.5% / 1% / none, stop 0.5% / 1%.

## Prices, costs, rules (as part 1)

- Entry at the open of the bar after the signal; stop and target from the bars' high / low, stop first when
  both could fire; out at the close of the 15:15 bar.
- Shares / NIFTYBEES intraday: Kotak charges as `config/orb_test.toml`; slippage base 0.05% a side, stress 0.10%.
  Each share trade Rs 1.5 lakh (margin about Rs 30,000), at most 5 a day; NIFTYBEES Rs 7.5 lakh (5x, one a day).
- Options: as part 1 (real open / close, 1 and 2 points a leg); the morning budget: all spreads opened on a day may
  lose Rs 31,500 at most.
- No trade may lose more than Rs 31,500; no new trade after a -20% month.

## Periods and pass marks (fixed)

Find Jul 2022 - 2023, confirm 2024, portfolio scored on Jul 2022 - 2024, final 2025 - Nov 2026 ONCE a round.
Option families reuse 2025-26, already seen for expiry-morning trades (weaker evidence; said in the result).
Pass (both periods): 90%+ won, worst month -20% or better, drawdown 30% or less, every year profitable, profit at
stress costs, 100+ trades, ROI a month above F&O (5.56% / 6.59%). A cell: 20+ find trades, 90%+ won, profit at
base and stress; again 90%+ won and profit in 2024 (5+ trades).
Every family is ALSO reported by its best 2022-24 ROI whatever its win rate, so the owner sees what each could do
under a different rule; that is information only, nothing is chosen from it.

## The loop

Round IN6 runs all five. Each later round is written in the log before its result, from what failed, and touches
only the families that came closest. Stops when a portfolio passes or a round adds nothing new.
