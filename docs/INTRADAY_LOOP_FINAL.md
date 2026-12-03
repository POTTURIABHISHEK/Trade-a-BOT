# Intraday loop: final result (3 Dec 2026)

Plan `docs/INTRADAY_LOOP_PLAN.md` (pass marks fixed before any result); rounds `docs/INTRADAY_LOOP_LOG.md`; tool
`tools/intraday_loop_in.py`. Real daily open / high / low / close prices, 2022 - 27 Nov 2026, Rs 1.5 lakh.

**Verdict: no intraday system meets the F&O conditions with a better ROI than F&O. Intraday stays WATCH ONLY.**

| Round | What | 2022-24 | 2025 - Nov 2026 |
|---|---|---|---|
| IN1 shares | 7,008 situation x shape cells | 0 cells at 90%+ won (best profitable: 75%) | not run |
| IN1/IN2 options | 120 cells; best 40, no limit per day | 6.29% a month, PASS | **-4.82%**, 68% won: FAIL |
| IN3 options | no weekday; strikes by VIX | 10.71% a month, PASS | **-1.93%**, 88% won, worst -52%: FAIL |
| IN4 options | your rule: a morning's spreads may lose Rs 31,500 at most | 4.65% (below F&O 5.56%) | 0.82% (information only) |
| IN5 options | split by the in-day call (bullish / bearish / sideways), then situations | 2.27% (Apr 2023-24) | not run |
| IN6 five NEW families | OI walls, put-call ratio, NIFTYBEES last hour, VWAP stretch, relative strength | 2.50% (only expiry-day options kept) | not run |
| IN7 BANKNIFTY options (data gap) | 48 BANKNIFTY expiry-day cells + IN6 NIFTY cells, one Rs 31,500 morning budget | 2.83% on today's calendar (5.86% with the old weekly BANKNIFTY, not tradable now) | not run |
| IN8 stock options on gap days + budget by worst case | S1 fade / follow / both; puts vs calls budget | 3.07% (index cells; S1 none kept, best 75% won) | not run |
| IN9 shares from the daily files, 2016-2026 | buy / short at the open, target / stop / close, 9 situations | no cell at 90% with profit; best return 4.98% at 47% won, worst month -87% (information) | not run |
| IN10 / IN11 shares, separated first (18 segments) | regime x VIX x share trend, then shapes x situations | 2.50% (91.6% won; 2022-24 1.99%, 0.01% at stress) | not run |
| IN12 cut the IN11 losses | drop losing cells; stop 1-3% / time exit on real 15-minute bars | real bars: 84-86% won, ~0 net; every stop negative; 1.45% a month 2022-24 | not run |
| IN13 calendar effects + pair trades (shares) | weekday / month part / holidays / expiry week; correlated pairs | 0 cells (pairs best 68% won, 50-63% on 2022-24) | not run |
| IN14 shares on real 15-minute bars, wins bigger than losses (60%+ won proposal) | opening-range breakout; gap + first bar; move by 10:15; stops at price levels, 1-2x targets | 0 cells (shuffle 0-3); best cells 70-79% won in 2022-23 fall to 40-55% in 2024; breakouts lose about the cost of a trade | not run |
| IN15 follow the big movers (shares) | fingerprint of 3%+ movers (gap, volume, range, yesterday move); trend started yesterday; 1-2% target | fingerprint holds in 2024 (2.6-3.1x) but predicts size, not direction; 0 trade cells kept | not run |
| IN16-IN17 big-mover loop (shares) | fingerprint + wait for range break; + market the same way | IN16 0; IN17 3 cells (60-65% won 2022-24) but portfolio FAIL, and the best cell lost in 2025-26 (seen by a debug run) | seen, fails |
| F&O round W1, for comparison | | 5.56% | 6.59% |

## What the loop found

1. **Shares cannot reach 90% won.** Buying or shorting at the open with any stop / target, in any situation
   (gap, trend, VIX, market gap, weekday): the best profitable cell won 75%. Same as the 60+ earlier share versions.
2. **The only intraday edge is selling NIFTY call spreads 0.75-1% out on the EXPIRY morning**, held to the
   settlement (95-100% won in 2022-24).
3. **Issue 1, calendar:** "Thursday" looked like a situation because it was the expiry day. NSE moved NIFTY's
   weekly expiry to Tuesday from Sep 2025; the Thursday cells then lost Rs 1.85 lakh (60% won). Fixed in IN3.
4. **Issue 2, stacking:** the high ROI in 2022-24 came from opening 8-14 near-identical spreads each expiry
   morning: one bet x 13. Four bad days in 2025-26 lost Rs 2.76 lakh. With your 1-lot / Rs 31,500 rule applied to
   the morning, 2022-24 falls to 4.65% a month.
5. **Issue 3, the edge shrank:** on 2025-26 the same expiry-morning spreads won about 89% (from 95-100%) and
   made 0.82% a month. Likely reasons (not proven): SEBI's Nov 2024 expiry-day rules (bigger lots, extra margin,
   one weekly expiry per exchange) and more expiry-day selling by others.

## Why the loop stopped

The 2025-26 period has now been looked at three times. Another round would be fitting to it, which is how the
2022-24 "passes" above turned into losses. The honest ceiling: intraday NIFTY options about 4-5% a month in
2022-24, under 1% a month in 2025-26, below F&O in both.

## What could change this (owner's choice; each needs a new plan)

- Intraday 1-minute option prices for 2025-26 (Kotak history download, owner runs it with the key) to test
  in-day exits and entries after 9:15 on the expiry morning: the daily open / high / low / close cannot.
- Record live expiry-morning quotes during paper trading (Live Paper Day already saves live quotes) and re-test
  after 3 months of real 2026-27 data.
