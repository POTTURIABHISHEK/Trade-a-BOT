# Intraday loop: round log

Each round is written here BEFORE its result. Plan and pass marks: `docs/INTRADAY_LOOP_PLAN.md` (fixed).
What has been tried: `docs/INTRADAY_LOOP_CONTEXT.md`.

## Round IN1 (3 Dec 2026, before any result)

As the plan: options (135 shapes) and shares (24 shapes) x every situation alone and in pairs; find 2022-23,
confirm 2024, portfolio 2022-24 by return on capital; final once only if every mark passes on 2022-24.

IN1 result (options): 120 cells kept; portfolio 2022-24 base 10.34% a month, 95.1% won, every year +, drawdown
6.6%, but worst month -22.6% (2024-05): FAILS the -20% mark only. Stress 9.45%, worst -23.7%.

## Round IN2: cut the worst month (3 Dec 2026, after IN1, before any IN2 result)

Cause looked for (as F&O W1): several spreads on the SAME side opened the same morning (call spreads 0.75% and 1%
out, wings 100 and 200, are one bet four times). Fixes, each alone and together, on the IN1 kept cells:
  G1 at most 1 spread per side (put / call; a condor is both) per day.
  G2 at most N spreads a day, N in 1, 2, 3.
  G3 only the best K cells by 2022-24 return on capital, K in 10, 20, 40.
All pass marks unchanged. Choice: the passing setting with the highest 2022-24 base ROI; tested ONCE on 2025 -
Nov 2026. If none passes, the worst months are studied before IN3.

IN2 result: 1 setting passed 2022-24 (any side, no day cap, best 40 cells: 6.29% a month, worst -10.3%). FINAL
(once): **FAILED**: 738 trades, 68.3% won, -4.82% a month, worst month -50.7% (2026-10).
Root cause (data/test_results/intraday_loop/in2_final_trades.csv): cells chosen on "weekday=Thu" were a stand-in
for expiry day in 2022-24; NSE moved NIFTY's weekly expiry to TUESDAY from Sep 2025, so they then sold the same
spreads with days left: 524 trades, 60% won, -Rs 184,978. Cells chosen on the real expiry day: 214 trades, 88.8%
won, +Rs 18,672 (still weaker than 2022-24).

## Round IN3: no calendar stand-ins; strikes by VIX (3 Dec 2026, after IN2, before any IN3 result)

Note: the final period has now been seen once (IN2); IN3's final is a second look and counts as weaker evidence.
Changes, fixed before the result:
  1. Weekday removed from the situations. In its place: trading days to the nearest expiry (0, 1, 2, 3+), which
     stays true when NSE moves the expiry day.
  2. More shapes: sold strike set by VIX, k x the expected day move (VIX / sqrt(252)), k in 1.0, 1.5, 2.0, 2.5
     (the S1 idea from F&O), same wings and stops.
Then as IN1 + IN2: find 2022-23, confirm 2024, the same IN2 settings grid; choice = highest 2022-24 base ROI that
passes every mark; final once.

IN3 result: 92 cells; best 2022-24 setting 10.71% a month (passes). FINAL (second look): **FAILED**: 694 trades,
88.0% won, -1.93% a month, worst month -52.2% (2025-04). Root cause (in3_final_trades.csv): STACKING. On average
8 and up to 14 spreads were opened the same morning, nearly all call spreads 0.75-1% out on the expiry day: one
bet placed 13 times. Four days lost Rs 2.76 lakh (17 Apr 2025 -90,971; 2 Jan 2025 -69,674; 13 Oct 2026 -59,998;
15 May 2025 -55,396). Shares IN1: 0 of 7,008 cells kept; the best PROFITABLE share cell won 75% (2022-23).
Shares are closed: share direction trades do not reach 90% won (also the 60+ earlier share versions).

## Round IN4: the business rule applied to the whole morning (3 Dec 2026, after IN3, before any IN4 result)

The spreads opened on one morning are one bet. Business rule (as F&O, a trade may lose at most Rs 31,500): the
sum of the most every spread opened that day can lose (capital = wing x 65 less credit) is at most a day budget B,
B in 31,500, 20,000, 10,000; with any side or 1 per side; best 20 / 40 / all IN3 cells. Nothing else changes (IN3
cells, situations and shapes). Choice: highest 2022-24 base ROI passing every mark; final once (a THIRD look at
2025-26: weak evidence, reported as such). If it fails, the loop stops and the ceiling is reported: a new round
would only be fitting the final period.

IN4 result: with the day budget no setting passes 2022-24 (best: any side, best 40 cells, Rs 31,500 a day: 4.65%
a month, 95.4% won, worst -6.8%; below F&O's 5.56%). Final NOT a pass round. For information only (third look,
nothing chosen from it): 2025 - Nov 2026 0.82% a month, 89.7% won, worst month -11.4%, a losing year; stress 0.22%.

## Loop stopped (3 Dec 2026)

By the stop rule written in IN4. Ceiling and reasons: `docs/INTRADAY_LOOP_FINAL.md`.

## Round IN5: split by the in-day call, as F&O splits by day type (owner 3 Dec 2026; before any IN5 result)

Owner: the days are already separated (bullish / bearish / sideways); use that, then situations, for better ROI.
The end-of-day labels are known only after the close, so they cannot choose an intraday entry. The IN-DAY call
can (round C0, 93% right): development = its walk-forward calls Apr 2023 - Dec 2024 (308 days); final = the
saved calls 2025 - Nov 2026 (`data/quality_results/intraday_final_calls_2025_2026.csv`, 369 days).
- Trade at the call time, the F&O way: bullish -> sell a put spread below NIFTY; bearish -> sell a call spread
  above; sideways -> sell an iron condor. Sold strike 0.25%, 0.5%, 0.75%, 1% from NIFTY at the call, or 0.5x / 1x
  the VIX day move; wing 100 or 200; nearest expiry; out at the REAL option close (expiry day: settled). No stops
  (an intraday stop cannot be checked without minute option prices).
- Entry price MODELLED (Black-Scholes, each leg's volatility from its REAL previous close, NIFTY at the call from
  the 15-minute copy scaled to the real previous close). Before any result the model is checked: modelled price at
  15:30 vs the real close of the same contracts; the median error is reported and subtracted from every modelled
  sale (base); stress = 2 points a leg more and sold-leg volatility x0.9.
- Situations inside each call: call time (before 12:00 / 12:00 and later), days to expiry (0, 1, 2+), VIX (under
  15, 15+), gap, 20-day trend; each alone and in pairs, within each call type.
- Same marks and rules: 15+ development trades a cell, 90%+ won, profit at base and stress; portfolio with the
  morning budget (all spreads opened that day may lose Rs 31,500 at most); ROI above F&O (5.56%); final once.
- Caution, fixed now: 2025-26 has been seen 3 times for expiry-morning trades; IN5 is a different trade (entry
  after the call), but it is still the same months. A pass is a candidate for live paper only, not approval.

IN5 result (`docs/INTRADAY_LOOP_IN5.md`): model check 1,432 contracts, real / modelled close median 1.030 (applied).
248 call days Apr 2023 - Dec 2024 (bullish 126, bearish 89, sideways 33); 1,260 cells; 8 kept, ALL on the expiry
day (bearish -> call spread, bullish -> put spread, 0.25-0.5% from NIFTY). Portfolio with the Rs 31,500 morning
budget: 2.27% a month, 95.5% won, worst -5.4% (F&O 5.56%): FAILS the ROI mark. Final not run. Sideways days: no
cell. Loop stopped again: the day split points to the same single edge (expiry day) as IN1-IN4.

# Part 2: new strategy families (plan `docs/INTRADAY_NEW_PLAN.md`)

## Round IN6 (3 Dec 2026, before any result)

All five families N1-N5 as the plan: situations (gap, VIX, trend, expiry day, previous-day move; plus PCR and wall
distance for options, the share's own gap and move so far for shares) alone and in pairs, x each family's shapes.

IN6 result (`docs/INTRADAY_NEW_RESULT_IN6.md`): 17,484 cells, 7 kept, ALL options on the expiry day (N1 1, N2 6).
Portfolio Jul 2022-24 with the Rs 31,500 morning budget: 2.50% a month, 95.2% won, worst -2.4% (below F&O's
5.56%): fails the ROI mark; final not run. Shares / NIFTYBEES (N3-N5): best profitable win rates 61-78%; none near
90%. N3 last-hour momentum: no edge on NIFTY (-0.20% a trade). N4 VWAP stretch: high return a trade in the table,
but year by year (2022-24 only) it loses in 2022 and 2023 and one year / one checkpoint makes it (2024 12:15
+Rs 6.7 lakh while 11:15 -Rs 3.3 lakh): not an edge; likely bad bars in the gap-filled 15-minute data. N5
relative strength: 28-78% won, no robust profit. Shares list = shares the old tool watched in 2026 (leans to
survivors).

## Part 2 stopped (3 Dec 2026)

A next round would only refine the expiry-day option cells again (the same edge as IN1-IN5, capped by the morning
budget at about 2.5-4.7% a month on 2022-24). Under the F&O rules (90% won, ROI above F&O) no intraday strategy
passes. Ceiling and choices: `docs/INTRADAY_LOOP_FINAL.md`.

# Part 3: the gap left in the data (owner 3 Dec 2026: "find the strategies from the gaps")

## Round IN7 (3 Dec 2026, before any result)

Gap: the options file also holds BANKNIFTY (Jan 2022 - Nov 2026, 175 expiry days), never used by any intraday
round (IN1-IN6 were NIFTY only). Same trade as the only edge found so far (sell a spread at the open, out at the
real close; expiry day: settled at the index close), with the IN6 option shapes scaled to BANKNIFTY:
- put / call / condor; sold strike 0.5 / 0.75 / 1 / 1.5% from the open or at the previous day's OI wall (+0 / 100
  / 200 points); wing 200 or 400; strike step 100; lot 30 (today's lot; NIFTY 65 as before); 1 / 2 points a leg
  slip (base / stress); BANKNIFTY index daily from `index_sector_and_vix/BANK_SECTOR.csv` (checked against the
  options file's underlying before use). Situations as IN6, from BANKNIFTY's own gap, move and trend, plus VIX,
  PCR, wall distance and expiry day.
- Cells: found on Jul 2022 - 2023 (weekly BANKNIFTY expiries then), confirmed 2024; same cell marks as IN6.
- IMPORTANT, fixed now: BANKNIFTY weekly expiries ended in Nov 2024; today it expires on the last Tuesday of the
  month, the same day as a NIFTY weekly expiry. A result that needs weekly BANKNIFTY expiries cannot be traded
  live. So the portfolio is scored on TODAY's calendar: BANKNIFTY cells only on its monthly expiry day (or non-
  expiry days if a cell is kept there), together with the 7 NIFTY cells kept in IN6, one Rs 31,500 morning budget
  across both indices. The "as traded then" portfolio (all weekly expiries) is shown for information only.
- Pass marks as before (90%+ won, ROI above 5.56%, ...). Final 2025 - Nov 2026 once, only if today's-calendar
  portfolio passes (BANKNIFTY never looked at in 2025-26 before; NIFTY cells seen before: said in the result).
- If it fails, the result says why in numbers (how much the morning budget allows a month) and the loop stops.

IN7 result (`docs/INTRADAY_NEW_RESULT_IN7.md`): index check 590 days, BANK_SECTOR = options underlying. BANKNIFTY
36,070 trades; 48 cells kept, ALL on the BANKNIFTY expiry day (put spread 1% out, condor 1% out, OI-wall puts).
Portfolios Jul 2022-24, one Rs 31,500 morning budget: NIFTY only 2.50%; NIFTY + weekly BANKNIFTY (as traded then,
information) 5.86% a month, 93.9% won, worst -3.4%, every year + (it WOULD beat F&O's 5.56%, because it had about
8 expiry mornings a month instead of 4); on TODAY's calendar (BANKNIFTY monthly only) 2.83%, worst -7.6%, a losing
year: FAILS. Final not run. Finding: the edge is per expiry morning; ROI depends on how many expiry mornings a
month exist. Live today: NIFTY weekly (NSE, Tuesday) and SENSEX weekly (BSE, Thursday). SENSEX options are NOT in
the data: testing them needs BSE option history (owner's decision; no download made).

## Round IN8 (3 Dec 2026, before any result; owner: "find a few more, run the loop")

Two gaps left that the data can test:
1. **S1 stock-option spreads on gap days** (`stock_options_gap_days_daily.csv`, 279 shares, never used). At the
   open, a share that gapped (the file's gap) is sold a spread out of the money: FADE the gap (gap up -> call
   spread above, gap down -> put spread below), FOLLOW it (the other side) or both (condor). Sold strike the first
   listed strike at least 2 / 3 / 5% from the open, wing the next 1 or 2 listed strikes; nearest expiry; out at the
   real close; 1 / 2 ticks (0.05 / 0.10) a leg slip; skip a leg with volume under 10 contracts. Lot is NOT in the
   file: lot = Rs 15 lakh / share price (today's NSE minimum contract), rounded; a trade whose wing x lot exceeds
   Rs 31,500 is skipped. Situations: gap size (1-2 / 2-4 / 4%+), gap side, VIX, NIFTY trend, sold distance in
   daily moves. Same find / confirm / cell marks as IN6. At most 5 share spreads a day, inside the Rs 31,500
   morning budget with the index spreads.
2. **Budget counted correctly (engineering, not a looser rule).** IN4-IN7 added the put side and the call side
   of the day's index spreads into the Rs 31,500 budget, but on a settled expiry day both cannot lose. New count:
   the day's worst case = the larger of (all put spreads' max losses) and (all call spreads' max losses), NIFTY and
   BANKNIFTY assumed to fall or rise together; condors count their wing once on each side. Still Rs 31,500 at most.
Portfolio on today's calendar (IN7 NIFTY + monthly BANKNIFTY cells + any S1 cells), ROI above F&O to pass; final
once only if it passes (2025-26 seen before for the index cells: said in the result).

IN8 result (`docs/INTRADAY_NEW_RESULT_IN8.md`). Two fixes before the result was used, both to the tool, not the
marks: (a) stock trades whose credit was 95%+ of the spread width were skipped as stale prices (the first run
showed impossible negative risk); (b) the "adds both sides" budget counted earlier condors twice; fixed, it now
gives IN7's 2.83%. S1 stock-option spreads on gap days: 7,770 trades on 1,257 share-days, 0 cells kept; best
profitable win rate 75% (fade the gap, 5% out); few find trades (151 share-days) and thin prices. Budget by
worst case (puts vs calls): 407 trades, 3.07% a month, 94.3% won, worst month -12.1%, a losing year: FAILS.
Final not run. Part 3 stops: what the data holds has now been tested; the remaining gap is SENSEX weekly options
(BSE), which needs data the owner has to approve getting.

# Part 4: intraday on stocks from the daily files (owner 3 Dec 2026: "try on stocks for intraday")

## Round IN9 (3 Dec 2026, before any result)

Gap: every share round so far used the 15-minute set (201 shares, Jul 2022 on). The NSE daily files (all shares,
Jun 2016 - Nov 2026, split-safe chain from `short_term_loop.wide()`) were never used for intraday. A trade that
enters at the OPEN and leaves at a target, a stop or the CLOSE can be tested from daily prices; when the day's
range holds both the target and the stop, the STOP is taken (worst case, as the 15-minute data cannot be trusted).
- Universe each day: the 200 shares with the most money traded over the previous 60 days (known the day
  before), raw price Rs 100+.
- Shapes: buy or short at the open; target 0.5 / 1 / 1.5 / 2% or none; stop 0.5 / 1 / 2% or none; out at the
  close. Each trade Rs 1.5 lakh (margin about Rs 30,000), at most 5 a day, a share once a day; Kotak intraday
  charges; slip 0.05% a side (stress 0.10%). Intraday circuit limit 20% keeps every loss under Rs 31,500.
- Situations known at 9:15: the share's own gap (5 buckets), its previous-day move (5), close vs its 20-day
  average (4), its 5-day move (4), open above yesterday's high / below yesterday's low / inside; NIFTY gap, VIX,
  NIFTY trend. Each alone and in pairs.
- Periods: find Jul 2016 - 2021, confirm 2022 - 2024, portfolio scored Jul 2016 - 2024 AND 2022 - 2024 alone;
  final 2025 - Nov 2026 once, only if a portfolio passes (share open-to-close trades never looked at on it).
- Cell: 100+ find trades, 90%+ won, profit at base and stress, every find year profitable; again 90%+ won and
  profit in 2022-24 (20+ trades). Portfolio pass marks as F&O (ROI above 5.56% a month).
- Also reported, information only (nothing chosen from it): the best ROI a month of a portfolio whatever its
  win rate, so the owner sees what shares could do under a different rule.

IN9 result (`docs/INTRADAY_NEW_RESULT_IN9.md`): 456,783 share-days, 40 shapes, 19,080 cells, 0 kept. 90%+ won
only with a 0.5% target and no stop (93% / 90% on 938 / 843 trades), earning about nothing (-0.21% / +0.12% a
trade on margin) and failing the confirm years. Best return whatever the win rate: buy the open after a 2%+ gap
down: about 47% won as a portfolio, worst month -87%, profit from crash rebounds 2016 / 2018 / 2020; 2022 loses.
Final not run. Part 4 stops: intraday share trades cannot reach the F&O marks in 10 years of daily data either.

# Part 5: separate first, then find the gaps, then the strategy (owner 3 Dec 2026)

Owner: separate the data first; each separated part can then get the strategy that profits in it; run until a
strategy is found.

## Round IN10 (3 Dec 2026, before any result)

Step 1, separation (all known before 9:15, from previous closes only). Every share-day of IN9 goes into ONE of
18 segments = market regime x volatility x the share's own trend:
- market regime: NIFTY's previous close above both its 20- and 50-day averages = UP, below both = DOWN, else
  SIDEWAYS;
- volatility: VIX previous close under 13 / 13-18 / 18+;
- share trend: its previous close above / below its own 50-day average.
The size and the plain open-to-close behaviour of each segment are reported first (the map of the data).
Step 2, gaps: for each segment, which IN9 shapes come closest and which lose (shown per segment).
Step 3, strategy: inside each segment, IN9's 40 shapes plus a 0.3% target (2 x 2 more shapes: buy / short,
stop none / 1%) x IN9's situations alone and in pairs. Same cell marks as IN9 (100+ find trades Jul 2016-21,
90%+ won, profit at base and stress, every find year profitable; 90%+ won and profit on 2022-24 with 20+).
Portfolio: kept cells of all segments together (each day a share-day belongs to one segment), 5 trades a day,
Rs 1.5 lakh, F&O marks on Jul 2016-24 AND 2022-24; final 2025 - Nov 2026 once if it passes.
Risk said now: 18 segments x ~44 shapes x ~400 situations is ~300,000 cells; some will pass the find years by
luck, which is what the 2022-24 confirm and the final are for.
Loop: if IN10 fails, ONE more round (IN11) may change only what the result shows came closest; then stop.

IN10 result (`docs/INTRADAY_NEW_RESULT_IN10.md`): 377,784 cells in 18 segments, 0 kept. The separation helped:
16 of 18 segments hold a cell at 90%+ won in the find years AND 85-98% on 2022-24 (mostly: short at the open
after a 0.5-2% gap up / a 3%+ move, target 0.3-0.5%, no stop), earning 0.1-0.7% of margin a trade. What stopped
them: the cell mark "every find year profitable", which IN9 added; F&O's cell marks do not have it (F&O checks
every year on the portfolio).

## Round IN11 (3 Dec 2026, before any result; the one round allowed after IN10)

Only change: the cell marks go back to the F&O / IN6 ones (100+ find trades, 90%+ won, profit at base and
stress; 2022-24: 20+ trades, 90%+ won, profit). No per-year test on a cell. Everything else as IN10. The
portfolio must still pass every F&O mark (every year profitable, worst month -20% or better, drawdown 30% or
less, ROI above 5.56%) on Jul 2016-24 AND on 2022-24 alone, then the final 2025 - Nov 2026 once. After IN11 the
loop stops whatever the result.

IN11 result (`docs/INTRADAY_NEW_RESULT_IN11.md`): 21 cells kept in 8 segments (all NIFTY SIDEWAYS or DOWN with
VIX 13+; buy / short at the open, target 0.5% (one 0.3%), no stop; 90-97% won in the find years, 90-94% on
2022-24). Portfolio (5 a day): Jul 2016-24 2.50% a month, 91.6% won, worst month -13.7%, drawdown 8.5%, every
year +; 2022-24 1.99%. At stress costs (0.10% a side) 2022-24 makes 0.01% a month: the edge is about the size of
the costs. FAILS the ROI mark (5.56%). Final not run. Loop stops (rule written in IN10).
First share strategies to reach 90% won as a portfolio; not usable as they are: too small for the ROI mark and
too close to the costs (daily data also assumes the exact open price and a fill when the target is touched).

## Round IN12: cut the losses of the IN11 share strategies (owner 3 Dec 2026; before any result)

Diagnosis (find years 2016-21 only, `in11_dev_trades.pkl`): 1,245 trades, 97 losses (7.8%). Wins average
Rs 520, losses Rs 3,314: one loss = 6.4 wins; losses take 54% of the gross wins. 61 losses of Rs 2,000+ make 91%
of the loss money. Losers went 3% against at the median before the close (winners 1.2%, but the daily bar cannot
say whether before or after the target). Losses are a little more likely when NIFTY moves against the trade
(9.7% vs 6.2%). 87% of days have all trades on one side. Four cells lost money in the find years.
Fixes tested (nothing else):
- A (daily data): drop the cells whose portfolio trades lost money in 2016-21 (found on find years only);
  scored on 2022-24.
- B (15-minute bars, the only way to know the order of target and stop): replay each 2022-24 trade whose share
  has 15-minute bars (288 of 382; 31 of 39 losses) with a stop of none / 1% / 1.5% / 2% / 3% and a time exit
  (target not hit by 10:15 / 11:15 / 12:15 / 13:15 -> out at that time) or none: 25 rules; stop first inside a
  bar. Check first: the no-rule replay must agree with the daily result for most trades (agreement reported).
  Rule chosen on Jul 2022 - Dec 2023 (highest net with 90%+ won), checked on 2024 (must beat no rule on net
  and on the loss money). Small sample: said in the result.
Pass marks unchanged; this round is about the losses, so its result is reported as loss money, win rate and
ROI before / after. Final 2025-26 only if the refined portfolio passes every F&O mark (not expected: IN11 makes
2%).

IN12 result (`docs/INTRADAY_NEW_RESULT_IN12.md`). A: dropping the 4 cells that lost in 2016-21 does not help on
2022-24 (net Rs 1.07 lakh -> 0.83 lakh; same 90.4% won). B: on real 15-minute bars (288 trades; the replay
agrees with the daily win / loss on 94%) the IN11 trades win only 84.5% (Jul 2022-23) and 86.4% (2024) and make
about nothing (Rs 5,852 on 148 trades; Rs 5,620 on 140). EVERY stop (1-3%) turns the net negative: the stop hits
winners that dip and then reach the target. A time exit at 11:15 cuts the average loss (Rs 2,477 -> 1,421) but
the win rate falls to 76%. No rule passes; the 2024 check fails. With the real bars put in, the IN11 portfolio
on 2022-24 is 1.45% a month at 88.9% won (daily data said 1.99% / 90.4%).
Finding: the losses are the price of the high win rate (no stop, small target); they cannot be cut without
cutting the wins, and on real bars the edge is close to zero. The IN11 share strategies are NOT an edge to trade.
Loop stops.

# Part 6: keep searching intraday (owner 3 Dec 2026 chose this over BANKNIFTY F&O / SENSEX / paper; warned that
# more rounds on the same data mostly find chance)

## Round IN13 (3 Dec 2026, before any result)

Two families never tested, plus two guards against chance (from IN12: daily prices flattered the trades).
- **C1 calendar effects, shares** (IN9 daily data 2016-26, IN9 shapes + 0.3% target): new situations known in
  advance: weekday; month part (first 3 / last 3 trading days / middle); holiday ahead (next trading day more
  than one weekday away) / after a holiday / neither; monthly-expiry week (the week of the last Thursday until
  Aug 2025, last Tuesday after) / not. Each alone and paired with each IN9 situation.
- **P1 pair trades, shares** (daily data): each share's partner = the top-200 share with the highest correlation
  of daily returns over the previous 250 days (refreshed each January, past data only). At the open, if the gap
  difference (share minus partner) is 1 / 2 / 3%+, short the one that gapped more and buy the other (Rs 75,000
  each), out at the close; also follow. Situations: IN9's for the first share, and the calendar ones.
- Cell marks: F&O / IN11 ones (100+ find trades Jul 2016-21, 90%+ won, profit at base and stress; 2022-24: 20+
  trades, 90%+ won, profit).
- Guard 1, real bars: every kept C1 cell is replayed on the real 15-minute bars for its 2022-24 trades that have
  them (target / close, as the cell); it must still win 90%+ with profit on 20+ trades, or it is dropped.
- Guard 2, chance: the calendar labels are shuffled across days (3 times) and C1 is searched again; the number of
  cells kept by chance is reported next to the real count. If the real count is not clearly above it, C1 is
  called chance.
- Portfolio of the surviving cells, 5 a day, Rs 1.5 lakh, F&O marks on Jul 2016-24 AND 2022-24; final once.

IN13 result (`docs/INTRADAY_NEW_RESULT_IN13.md`). Fix before the result: NSE weekend sessions (Muhurat, budget
day) got their own weekday label. C1 calendar effects: 23,364 cells, 0 kept (shuffled labels also 0, so no guard
was needed). P1 pairs: 14,170 pair-days (partner correlation 0.5+), 2,298 cells, 0 kept; best 68% won in the
find years, falling to 50-63% on 2022-24 (fade the share that gapped more). Final not run.

# Part 7: shares only, real 15-minute bars, a lower win rate with bigger wins (owner 4 Dec 2026: "I like you to do
# intraday on stocks, not F&O"; not expiry days). Information only: the owner's 90%-won rule is NOT changed; any
# strategy found here is reported for the owner's decision.

## Round IN14 (4 Dec 2026, before any result)

Why: IN1-IN13 showed that a 90% win rate on shares needs a small target and no stop, so one loss eats ~6 wins
(IN12). Here the target is the other shape: a stop placed at a price level, a target of 1-2x the risk or the
close, so wins can be bigger than losses.
- Data: data/test_results/intraday_new/bars.npz (203 shares, 15-minute bars, 12 Jul 2022 - 27 Nov 2026; slot 0 =
  09:15). Find Jul 2022 - Dec 2023; confirm 2024; final 2025 - Nov 2026 opened once, only if the portfolio passes.
- Entry only from bars already closed: the signal is a bar's close, the entry is the NEXT bar's open. Out at the
  target, the stop (stop first if both are inside one bar; a gap through the stop fills at the bar's open), or the
  15:15 bar's open. Rs 1.5 lakh per trade (needs intraday margin; same as IN9 / IN12), share charges, slip 0.05% a
  side (stress 0.10%).
- O1 opening-range breakout: range = first 1 / 2 / 4 bars (to 9:30 / 9:45 / 10:15). First later bar up to 12:15
  closing above the range high -> buy (below the low -> short). Stop: the range's other side, or its middle.
  Target: 1 / 1.5 / 2 x risk, or none (hold to 15:15).
- G1 gap and first bar: gap from the previous 15:30 close +1-2% / +2-4% / -1-2% / -2-4%; the first bar with the gap
  or against it; trade with the first bar, or fade it, at 9:30. Stop: the first bar's other end. Targets as O1.
- R1 move by 10:15: share's move from the open at the 10:15 bar's open +0.75-1.5% / 1.5%+ / -0.75-1.5% /
  -1.5%+; follow or fade. Stop: the day's low so far (buy) / high so far (short). Targets as O1.
- Risk over 3% of the entry price -> no trade.
- Situations (known at entry): every day; NIFTY UP / SIDEWAYS / DOWN (IN10, previous day); VIX under 13 / 13-18 /
  18+ (previous day); the market so far today (median share move from the open to the entry, up >0.3% / flat /
  down <-0.3%); each alone and in pairs.
- Cell marks (proposal for the owner, NOT approved): find 60+ trades, 60%+ won, average win >= average loss,
  profit at stress; 2024: 30+ trades, 60%+ won, average win >= average loss, profit at stress.
- Guard, chance: the situation labels are shuffled across days 3 times and the search rerun; kept-by-chance is
  reported beside the real count.
- Portfolio: kept cells ranked by find profit a trade at stress; up to 5 a day, one per share. Marks: 60%+ won,
  worst month >= -20%, drawdown <= 30%, every year profitable, profit at stress, 100+ trades, on Jul 2022 - 2024.
  ROI shown against F&O's 5.56%.

IN14 result (`docs/INTRADAY_NEW_RESULT_IN14.md`). 144 shapes, 4.69 million simulated trades on the real bars,
4,280 cells with 60+ find trades. **0 cells kept** (shuffled labels: 0, 0, 3 kept by chance). No shape makes money
on every day at stress costs: the opening-range breakouts lose about Rs 245 a trade (both periods), close to the
cost of a trade (charges about Rs 100 + slip about Rs 150 at stress on Rs 1.5 lakh). The best cells (gap days,
70-79% won with wins larger than losses in Jul 2022-23) fall to 40-55% won in 2024. Only 50 of 4,280 cells profit
at stress in both periods, 4 of them at 60%+ won in both: no more than chance would give. Finding: on these 203
shares, price moves after the open carry no stable edge larger than the cost of trading; this is the same wall as
IN9-IN13, now on real bars and without the 90% mark. Final not run.

## Round IN15: follow the big movers (owner 4 Dec 2026, before any result)

Owner: "check the high-conviction stocks that started the trend the day before; we just need 1-2% from the trade,
don't aim big; test the big movers' fingerprint; if a stock has it, it needs a trigger, then trade it (follow)".
Same data, costs, entry-on-next-bar and exit rules as IN14 (real 15-minute bars, 203 shares). Find Jul 2022 - Dec
2023 (features need 20 days, so from Aug 2022); check 2024; final 2025 - Nov 2026 once, only if the portfolio passes.
- Daily facts are built from the bars (open, high, low, close, volume a day).
- **Big mover day** (up): from the 9:30 bar's open, the high later that day (to 15:15) is 3%+ higher. Down: the
  low is 3%+ lower.
- **A. Fingerprint (find years only):** the share of big-mover days among stock-days with each fact, against the
  share on all days (lift). Facts, all known by 9:30: yesterday's move (buckets), where yesterday closed in its
  range, yesterday's volume vs its 20-day average, yesterday's range vs its 20-day average, yesterday's close
  above its 20-day high (below its 20-day low), up days in the last 3, today's gap, the first 15-minute bar's
  volume vs its 20-day average, the first bar's direction. Fingerprint facts = buckets with lift 1.5+ on 300+ find
  stock-days; a stock-day's score = how many it has. The 2024 lift of the score is reported (does it still pick
  big movers?).
- **B. Trades, follow only (buy for up, short for down):**
  - F1: fingerprint score 2+ / 3+ / 4+ / 5+.
  - T1 high-conviction trend started yesterday: yesterday +2%+ (or +3%+), closed in the top 20% of its range, with
    or without volume 1.5x+ its 20-day average (mirror for shorts).
  - Trigger: (a) the first bar moves the same way -> enter at 9:30; (b) a later bar (to 12:00) closes beyond the
    first bar's high (low) -> enter at the next bar's open.
  - Target 1% / 1.5% / 2% (not big); stop 1%, or the first bar's other end (risk over 3% -> no trade); else out at 15:15.
  - Situations: every day; NIFTY UP / SIDEWAYS / DOWN; market so far up / flat / down.
- Cell marks (proposal for the owner, the 90% rule unchanged): with a fixed 1-2% target the win and loss sizes are
  set by the rule, so the mark is 60%+ won AND profit at stress costs: find 60+ trades; 2024 30+ trades.
- Guard: shuffled situation labels, 3 times. Portfolio as IN14 (5 a day, one per share), marks as IN14 on Jul 2022 - 2024.

IN15 result (`docs/INTRADAY_NEW_RESULT_IN15.md`). A. The fingerprint is REAL and holds in 2024: a score of 3+ picks
big-up days 2.6x as often as an average day in the find years and 2.6x in 2024 (4+: 3.0x / 3.1x; 5+: 44% of 2024
days went 3%+ up). BUT the same facts (big gap either way, 2x+ volume or range, yesterday's 3%+ move either way, a
3x first-bar volume) lead both the up and the down lists: the fingerprint says a stock is about to move BIG, not
which way. B. Following it: 192 shapes, 1,143 cells, **0 kept** (shuffle 0, 0, 0); every shape loses on every
day (35-55% won, about -Rs 350 to -450 a trade at stress); only 1 cell profits in both periods. With a 1% stop on
a stock about to move 3%, the stop is hit about as often as the target. Final not run.
Correction (4 Dec, same day): the first IN15 run placed SHORT targets on the wrong side (every short booked a loss).
Fixed in `simulate` and rerun: still **0 kept** (shuffle 3, 1, 0); shorts lose about Rs 130-190 a trade at stress
instead. The fingerprint part (A) was not affected. IN14 used a different target formula and was checked: correct.

# Part 8: the big-mover loop (owner 4 Dec 2026: "you found a way, run it in a loop with context engineering")

Context carried into every round (docs/INTRADAY_LOOP_CONTEXT.md): the fingerprint picks stocks that will move 3%+
(2.6-3.1x, holds in 2024) but not the direction; entries at 9:30 with a 1% stop lose (stop hit as often as target);
costs are about Rs 250 a trade at stress; marks stay the IN15 proposal (60%+ won and profit at stress, find AND
2024; 90% rule unchanged); a round is written here before it runs; 2025-26 is opened once, only for a passing
portfolio. Stop rule: stop at the first portfolio that passes Jul 2022 - 2024 (then the final once), or after
4 rounds (IN16-IN19) with nothing kept; then report the ceiling.

## Round IN16: wait for the direction on fingerprint stocks (before any result)

- Stocks: fingerprint score 2+ / 3+ / 4+ (IN15's up OR down list; both sides allowed, the trigger picks the side).
- D1 range break: range = first 2 / 4 / 6 bars (to 9:45 / 10:15 / 10:45); the first later bar up to 13:00 that
  closes beyond it -> next bar's open, that way. Stop: the range's other side, or its middle. Target 1 / 1.5 / 2%,
  or the 15:15 close.
- D2 strength confirmed: at the 10:15 / 10:45 bar's open the stock is above its VWAP so far, above its open, and
  0.5%+ ahead of the market's median move (mirror for shorts). Stop: the low (high) so far. Targets as D1.
- Risk over 3% -> no trade. Situations, costs, marks, guard and portfolio as IN15.

IN16 result (`docs/INTRADAY_NEW_RESULT_IN16.md`): 192 shapes, 1,176 cells, **0 kept** (shuffle 0, 1, 0). Waiting
for the direction alone does not pass. But all 7 cells that profit at stress in BOTH periods share one rule: the
fingerprint stock breaks its early range the SAME way as the market so far (buys with the market up, the short
with it down); about 50% won, wins larger than losses, Rs 20-340 a trade at stress. New context: the market's
direction may supply the missing direction.

## Round IN17: fingerprint stock + range break + the market the same way (before any result)

- Stocks: fingerprint 2+ / 3+ / 4+. Range: first 2 / 4 bars; first later bar to 13:00 closing beyond it.
- Market agreement at that bar (median share move from the open): +0.2% / +0.4% / +0.6% or more for a buy
  (mirror for a short); the stock must also be ahead of the market (its move from the open larger).
- Stop: the range's other side or its middle. Target 1.5 / 2%, or the 15:15 close.
- Situations: every day; NIFTY UP / SIDEWAYS / DOWN (market-so-far is now part of the rule).
- Marks, guard, portfolio unchanged (60%+ won AND profit at stress, find AND 2024). Also reported, as
  information only: cells with profit at stress in both periods at any win rate.

IN17 result (`docs/INTRADAY_NEW_RESULT_IN17.md`): 216 shapes, 423 cells, **3 kept**, all "fingerprint 2+ / 3+,
30-minute range break BUY, market already +0.6%+, stock ahead of the market, stop at the range's middle, target
1.5-2%": 60-65% won, Rs 130-350 a trade at stress in BOTH Jul 2022-23 and 2024. The shuffle guard does not test
these (they are "every day" cells; the market rule is inside the trade), so its count (10, 3, 4) means nothing here.
Portfolio Jul 2022 - 2024: FAIL (0.1% a month, 50.9% won, 2023 lost): the signals bunch on strong-market days, and
the 5-a-day cap keeps the earliest entries, which are weaker.
**Disclosure:** while checking the portfolio's trade count, a debug run printed 2025-26 for the best kept cell
(fingerprint 2+, target 1.5%), i.e. the final period was seen without a passing portfolio. It FAILS there: 2025
291 trades 49% won -Rs 92 a trade (base); 2026 181 trades 42% won -Rs 267. The 2022-24 edge did not hold.
**Loop stopped** (rule broken by the look, and the best idea failed out of sample). 2025-26 has now been seen four
times for intraday. Ceiling: the fingerprint finds big movers; the market's direction helped in 2022-24 only;
no stock-intraday strategy passes.
