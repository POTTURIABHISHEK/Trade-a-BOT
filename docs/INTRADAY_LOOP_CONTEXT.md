# Intraday loop: context (what has been tried, so rounds do not repeat)

## Before this loop (all failed; shares unless said)

- Opening range breakout orb-in-1: 1,889 trades, 11.6% won, -Rs 99,209 (2022-24). 10 refinements: 0 passed.
- 48 versions of six old strategies (gap fades, 30-minute breakout, big move, first 30-minute rise, gap down): 0.
- Trading NIFTYBEES after the in-day day call (93% right calls): 0 of 16 target / stop settings; final -Rs 29,234.
- Bullish / bearish / sideways day loops (docs/BULLISH_95_*, BEARISH_*): no pass at 90%+.
- F&O intraday EXITS on overnight spreads (round X1): every stop rule cut the ROI; holding was best.

## Lessons carried over from F&O

- The 90% win rate came only from SELLING out-of-the-money spreads (credit), never from direction trades.
- Worst months come from stacking put spreads into a fall and from wide wings (W1: 400-point wing fixed card A).
- Stops on sold options turned 95% winners into 60% (X1): the price touches and comes back.

## This loop

- IN1: see the log and result.
- IN1 shares: 0 of 7,008 cells at 90% won. CLOSED.
- IN1/IN2 options: weekday=Thu was an expiry stand-in; broke when NSE moved expiry to Tuesday (Sep 2025).
- IN3: stacking 8-14 same-side spreads each expiry morning = one bet x 13; four days lost Rs 2.76 lakh.
- IN4: morning budget Rs 31,500: 4.65% (2022-24), 0.82% (2025-26, information). LOOP STOPPED (final seen 3x).
- IN5: split by the in-day call (bullish / bearish / sideways) then situations: 8 cells, all expiry day; 2.27% a
  month on Apr 2023 - 2024 with the morning budget. Final not run.

## Part 2 (new families, plan docs/INTRADAY_NEW_PLAN.md)

- Never used before: option open interest (walls, put-call ratio); NIFTYBEES last-hour momentum; VWAP stretch;
  relative strength vs NIFTY. Data: 52 large shares and NIFTYBEES 15-minute Jul 2022 - Nov 2026.
- IN6: N1-N5 tried: 17,484 cells; only expiry-day option cells kept again (2.50% a month); N3 no edge; N4 VWAP
  stretch not robust (one year, likely bad bars); N5 under 80% won. STOPPED.

## Part 3 (data gaps)

- IN7 BANKNIFTY options (never used before): 48 expiry-day cells kept. With weekly BANKNIFTY (to Nov 2024) the
  NIFTY + BANKNIFTY portfolio made 5.86% a month (above F&O); on today's calendar (BANKNIFTY monthly) 2.83%, FAIL.
  The edge is per expiry morning. Next gap: SENSEX weekly options (BSE, Thursday) - no data held.
- IN8 stock-option spreads on gap days (S1): 0 kept, best 75% won (thin, stale prices). Budget by worst case
  (puts vs calls): 3.07% a month, a losing year. Part 3 STOPPED; only SENSEX weekly data is left as a gap.

## Part 4 (shares, daily files 2016-2026)

- IN9: 19,080 cells on 456,783 share-days, 0 kept. 90% won only with a 0.5% target and no stop (no profit).
  Gap-down rebound buys: high return but ~47% won, worst month -87%, profit only from crash years. STOPPED.

## Part 5 (separate first, then search; shares, daily files)

- IN10: 18 segments (NIFTY regime x VIX x share trend), 377,784 cells, 0 kept (per-year cell mark).
- IN11: F&O cell marks: 21 cells kept (sideways / down markets, VIX 13+, target 0.5%, no stop). Portfolio 2.50%
  a month, 91.6% won, every year +; 2022-24 1.99%, 0.01% at stress. Fails ROI; edge ~ costs. STOPPED.
- IN12 (cut the losses): one loss = 6.4 wins. On real 15-minute bars the IN11 trades win 84-86% and make ~0;
  every stop 1-3% makes it negative; time exit 11:15 halves the average loss but 76% won. Not an edge. STOPPED.

## Part 6 (owner chose: keep searching)

- IN13 calendar effects (weekday, month part, holidays, expiry week): 0 of 23,364 cells. Pair trades (correlated
  partner, gap difference): 0 kept, best 68% won, 50-63% on 2022-24.
- IN14 (owner: shares only, not F&O): real 15-minute bars, 144 breakout / gap / morning-move shapes with price stops and
  1-2x targets, 60%+ won proposal: 0 of 4,280 cells (shuffle 0-3). Moves after the open carry no edge above the
  cost of a trade (about Rs 250 on Rs 1.5 lakh at stress). Stock 15-minute bars start Jul 2022; Kotak 1-minute only from Jan 2022.
- IN15 big movers: a fingerprint of 3%+ movers (big gap, 2x volume / range, yesterday 3%+, 3x first-bar volume) holds
  in 2024 (lift 2.6-3.1x) but says SIZE not direction (same facts top the up and down lists). Following it with a
  1-2% target: 0 of 1,143 cells.
- IN16-IN17: the market's direction (buy fingerprint breakouts when the market is +0.6%+) gave 60-65% won in
  2022-24, but lost in 2025-26 (49% / 42% won; seen by a debug run, disclosed). Loop stopped.
