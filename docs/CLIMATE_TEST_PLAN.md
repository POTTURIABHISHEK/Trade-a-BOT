# Climate test: every situation across 10 years

Written 1 Dec 2026, before any result. Owner (1 Dec): the tool must work in any situation, tested over more years so
we can say it works in different market climates, not one period.

## Data and the two stand-ins (stated limits)

- Daily NIFTY and India VIX: Dec 2016 - Nov 2026. Real NIFTY option closes: 2022-2026 only. Intraday: Oct 2022 on.
- **Day type before Oct 2022 = the day's close move** (all situations enter near the close): bullish +0.39% or more,
  bearish -0.39% or less, sideways within +-0.11% (the in-day thresholds at the 15:15 checkpoint). Its agreement with
  the real in-day calls is measured on Apr 2023 - Nov 2026 and reported.
- **Option prices before 2022 are estimates** (Black-Scholes from VIX, ratios learned on 2022-24 real closes), entry
  at the close, 1 point worse per fill; also with premiums 20% lower. Expiries: monthly (last Thursday) before
  11 Feb 2019, weekly Thursday after; real expiry dates from 2022. A holiday expiry moves to the trading day before.
  The same estimate is also run on 2022-26 and compared with the real-price result, to show its bias.
- Estimated years can **reject** a situation (a loss year, a crash blow-up); they cannot prove one alone.

## Step 1: the three attached bullish situations, year by year

Put 2% below, put 1% below, bull put spread 1% / 800; no expiry-day entry; every bullish day. Reported per year
2017-2026 and for the climates: 2018 (IL&FS / mid-cap fall), Feb-Apr 2020 (COVID crash), 2022 (rate-hike bear
phase), plus the worst single trade and the worst month.
**Keeps its "clear" status only if:** profitable in at least 8 of the 10 years (estimated years with premiums 20%
lower), and no year loses more than the situation's best 2022-26 real-price year gained.

## Step 2: bearish and sideways days over 10 years

Development 2017-2021 (estimated prices, about 5 years and every climate above); final 2022 - Nov 2026 with REAL
prices. Families and grids as round 1 (`docs/SITUATIONS_REAL_PLAN.md`) plus round 4's sideways families. Choice on
development: profitable in at least 4 of the 5 years at premiums 20% lower, then highest total. Clear on the final
period by the full real-price rule (profit at 1 and 2 points, profit factor 1.2+, all four entry variants
profitable). Bearish worst trade: the owner's accepted limit (about Rs -31,500). One pass per family.

## Step 3: climate-aware situations (added 1 Dec 2026, after step 2, before any step 3 result)

Step 2 showed the climate decides: bearish-day put buying won in falling years (2018, 2022) and lost in rising ones
(2025-26); the bullish puts lost in 2018 and 2026. Step 3 adds a **climate**: NIFTY's previous close above its
200-day average = **up-climate**, below = **down-climate** (known before the day). Every family of step 2, plus the
bullish put sells (1.0 / 1.5 / 2.0 / 2.5% below; none / 500 / 800 protection), is tested separately in each climate.
Development 2017-2021 (estimated): **profitable at premiums -20% in every year that has 5+ trades of it, with 3+ such
years and 30+ trades** (bearish: worst within Rs -31,500); choice = highest development profit. Final 2022 - Nov 2026,
REAL prices, the full clear rule incl. the four entry variants. One pass; then the loop stops.

## Round 6: more situations (added 1 Dec 2026, before any round 6 result)

Owner (1 Dec): attach more situation-based strategies so the tool handles more conditions; loop until as many as
possible are clear, but never attach an unclear one. Rounds 1-5 and steps 2-3 used only the day type (and the
200-day climate) with the nearest weekly expiry. Round 6 adds **situations that are not just the day type** and a
**second, later expiry**. All facts are known at 15:05 on the day (move so far, previous VIX, previous closes).

**Situations** (move = today's close vs the previous close; VIX rank = previous VIX against the 252 days before it):
1. big fall: move -1.0% or less
2. fall streak: bearish day (-0.39% or less) after 2+ down closes in a row
3. bearish in fear: bearish day, VIX rank 80%+
4. bearish in calm: bearish day, VIX rank below 50%
5. quiet up: move +0.11% to +0.39% (no situation today)
6. quiet down: move -0.39% to -0.11% (no situation today)
7. big rise: move +1.0% or more
8. sideways in calm: sideways day, VIX rank below 50%
9. sideways in fear: sideways day, VIX rank 50%+

**Trades for every situation** (expiry 1 = the nearest weekly after today, expiry 2 = the one after; monthly before
11 Feb 2019): put sell 1 / 1.5 / 2 / 2.5 / 3 / 4% below (naked or 500-point spread); call sell 1 / 1.5 / 2 / 2.5 / 3%
above (naked or 500); strangle (put 1.5 / 2.5%, call 1.5 / 2.5%); put buy at the money or 1% below (alone or a
200-point spread); call buy at the money or 1% above (alone or 200). Each with expiry 1 and expiry 2.

**Choice on development 2017-2021 (estimated prices):** 30+ trades; profitable at premiums -20% in every year with
5+ trades, with 3+ such years; worst estimated trade within Rs -31,500 (the owner's accepted limit, now applied to
every new situation, bullish ones too). Choice = highest development profit. **One** chosen trade per situation.

**Clear on the final period 2022 - Nov 2026 (REAL prices):** 30+ trades, profit at 1 and 2 points, profit factor
1.2+, all four entry variants profitable, worst real trade within Rs -31,500, and real prices found for 80%+ of the
signals. Clear = attach (status "tested"); else not clear. One pass; then the loop stops for this round.

## Round 7: honest pricing for buyers, loss capped by design (added 1 Dec 2026, after round 6, before any round 7 result)

Round 6 showed two faults. (1) The estimates run 12-38% BELOW real prices, so bought options looked cheap: development
picked bought calls in 7 of 9 situations and every one lost with real prices. (2) The best seller (quiet up, put 3%
below, expiry after next: 96% won, profit every real year, all variants positive) broke the Rs -31,500 limit once
(Rs -39,729) because a naked sell has no cap.
Changes, everything else as round 6 (same 9 situations, same final rule):
- **Conservative development prices:** every sold premium x 0.8, every bought premium x 1.3.
- **Loss capped by design:** only spreads (put spread, call spread, iron condor) and bought options. At entry the
  largest possible loss (wing width minus credit, x 65, plus charges; or the premium paid) must be Rs 31,500 or less,
  else no trade. Grid: put spread 1 / 1.5 / 2 / 2.5 / 3 / 4% below, call spread 1 / 1.5 / 2 / 2.5 / 3% above, wings
  200 / 300 / 400 / 500; iron condor put 1.5 / 2.5%, call 1.5 / 2.5%, wings 300 / 500; bought put / call at the money
  or 1% out, alone or with a 200 wing; expiry 1 and 2.
One chosen trade per situation; one pass; then the loop stops for this round.

## Round 8: day-shape situations (added 1 Dec 2026, after round 7, before any round 8 result)

Owner (1 Dec): keep looping until at least five situations are attached, strictly within the rules. Round 8 uses the
day's SHAPE (open / high / low / close of NIFTY, from Kotak's quote at 15:05; the daily bar stands in for the 15:05
value in the test) and the VIX change. All known at 15:05.

**Situations** (prev = previous close; gap = open vs prev; range = (high - low) / prev):
1. gap up fades: gap +0.3% or more, close below open
2. gap up holds: gap +0.3% or more, close at or above open
3. gap down recovers: gap -0.3% or less, close above open
4. gap down extends: gap -0.3% or less, close at or below open
5. narrow range: range below 0.6%
6. wide range: range 1.5% or more
7. rise streak: up close after 2+ up closes
8. near 20-day high: up close, close within 1% of the highest high of the 20 days before
9. near 20-day low: down close, close within 1% of the lowest low of the 20 days before
10. VIX falling: VIX 5% or more below its previous close
11. VIX rising: VIX 7% or more above its previous close
12. strong close: close in the top quarter of the day's range (range 0.3%+)
13. weak close: close in the bottom quarter of the day's range (range 0.3%+)

**Method: round 7 unchanged** (conservative development prices: sold x 0.8, bought x 1.3; only spreads and bought
options, largest possible loss Rs 31,500 or less; same grid; development 2017-2021; one choice per situation).
**Clear: round 7's final rule PLUS profit in BOTH 2022-24 and 2025 - Nov 2026 with real prices** (the original
two-period part of the clear rule, restored because each further round raises the chance of a lucky pass).
A situation that overlaps an attached one is still a separate card; the check shows every fitting card.
One pass; then the loop goes on only with a NEW kind of situation, never by re-tuning a failed one.

## Rounds 9-11 (added 1 Dec 2026, after round 8, before any round 9-11 result)

Owner (1 Dec): attach at least 10 NEW situations (not counting the five attached), strictly within the rules.
**Method and clear rule: exactly round 8** (conservative development prices, loss capped by design, same grid, one
choice per situation, real-price final with both halves). Added for honesty, **reported only, never a gate**:
- **Luck check:** the chosen trade on random days of the same number from the same final period (all days, no
  expiry-day entry), 200 draws; reported as the share of random draws that earn as much as the situation. Over 50%
  means the situation adds little beyond the trade itself.
- **Same trade:** a passing situation whose trade equals an attached card's trade is marked "same trade as ...".

**Round 9: breadth and sectors** (11 sectors with full history: auto, bank, consumption, energy, FMCG, infra, IT,
metal, pharma, PSU bank, realty; plus Midcap; moves vs the previous close, at 15:05):
1. broad rally: 9+ of 11 sectors up; 2. broad fall: 9+ of 11 down; 3. split market: 5-6 of 11 up;
4. midcap leads: Midcap move at least NIFTY's + 0.5; 5. midcap lags: Midcap at most NIFTY's - 0.5;
6. bank leads: Bank at least NIFTY's + 0.5; 7. bank drags: Bank at most NIFTY's - 0.5;
8. defensive day: FMCG and pharma up while NIFTY is down; 9. IT leads: IT at least NIFTY's + 1.0.

**Round 10: calendar** (known in advance): 1-4. one / two / three / four or more trading days before the nearest
expiry (no expiry-day entry); 5. Monday; 6. Friday; 7. first 3 trading days of the month; 8. last 3 trading days of
the month; 9. the day before a market holiday (a weekday gap in the trading days).

**Round 11: trend and VIX level** (from previous closes): 1. above the 50-day average and the 200-day average;
2. above the 200-day but below the 50-day (pullback); 3. below both; 4. 5-day rise of 2%+ ; 5. 5-day fall of 2%+;
6. VIX below 12; 7. VIX 12 to 16; 8. VIX 16 to 20; 9. VIX 20 or more; 10. within 2% of the 52-week high.

## Round 12: the day after (added 1 Dec 2026, after rounds 9-11, before any round 12 result)

Rounds 9-11 attached six (midcap leads, bank leads, 3 days before expiry, Monday, uptrend, VIX 12-16). Round 12 uses
YESTERDAY's day (known before today opens); method, clear rule and the reported-only checks exactly as rounds 9-11.
1. after a big fall (yesterday -1.0% or less); 2. after a big rise (+1.0% or more); 3. after 3+ down closes in a row;
4. after a narrow range day (under 0.6%); 5. after a wide range day (1.5%+); 6. after a gap down (-0.3% or less);
7. after a gap up (+0.3% or more); 8. after a VIX fall (5%+ down); 9. after a VIX rise (7%+ up);
10. after a weak close (bottom quarter of the range, range 0.3%+); 11. after a strong close (top quarter).

## Round 13: large-share breadth (added 1 Dec 2026, after round 12, before any round 13 result)

Round 12 (the day after) attached nothing. Round 13 uses BREADTH across the 48 large shares the tool already quotes
live (`tools/news_stocks.py` ALIASES), from NSE's official daily files (2016 on; live: Kotak quotes at 15:05).
Stated limit: the list is today's 48 shares (survivorship). Method, clear rule and reported-only checks as round 9.
1. strong breadth: 75%+ of the shares up; 2. weak breadth: 25% or fewer up; 3. mixed: 40-60% up;
4. narrow leadership: NIFTY up, under 50% of shares up; 5. hidden strength: NIFTY down, over 50% up;
6. many at the high: 50%+ of shares within 0.5% of their day high; 7. many at the low: 50%+ within 0.5% of the low;
8. median share up 1%+; 9. median share down 1%+.

## Round 14: volatility premium and stretch (added 1 Dec 2026, after round 13, before any round 14 result)

Round 13 attached one (many at the high). Round 14 uses NIFTY's and VIX's previous closes only (saved live too).
Realised = NIFTY's 20-day standard deviation of daily moves x sqrt(252), in %. Method and rules as round 9.
1. rich premium: VIX / realised 1.5 or more; 2. thin premium: VIX / realised 1.1 or less;
3. VIX 10%+ below its 20-day average; 4. VIX 10%+ above its 20-day average;
5. VIX 5-day fall of 10%+; 6. VIX 5-day rise of 10%+;
7. tight 10 days: the 10-day high-low of closes under 2.5%; 8. loose 10 days: over 6%;
9. NIFTY within 1% of its 20-day average; 10. NIFTY 3%+ above its 20-day average.

## Round 15: large-share day shape (added 1 Dec 2026, after round 14, before any round 15 result)

Round 14 attached one (VIX 5-day fall 10%+). Round 15: the shape of the day across the 48 large shares (NSE daily
files; live: the same Kotak quotes at 15:05). Method and rules as round 9.
1. most above their open: 70%+ of shares above their open; 2. most below their open: 30% or fewer above;
3. calm spread: standard deviation of the 48 moves under 0.8%; 4. wide spread: over 1.8%;
5. many gapped up: 60%+ opened above their previous close; 6. many gapped down: 60%+ opened below;
7. many recovered: 60%+ at least 1% above their day low; 8. top-heavy: NIFTY's move above the median share's + 0.3;
9. broad-based: the median share's move above NIFTY's + 0.3.

## Round 16: calendar, part 2 (added 1 Dec 2026, after round 15, before any round 16 result)

Round 15 attached nothing. Round 16 (known in advance; method and rules as round 9):
1. Tuesday; 2. Wednesday; 3. Thursday (round 10 tested Monday and Friday);
4. monthly-expiry week: the nearest expiry is the last expiry of its month;
5. the week after: the previous expiry was the last of its month;
6. results season: 15 Jan - 15 Feb, 15 Apr - 15 May, 15 Jul - 15 Aug, 15 Oct - 15 Nov;
7. outside results season; 8. quarter-end month (March, June, September, December); 9. January.
Correction before any result: before 11 Feb 2019 every expiry was monthly, so situations 4-5 use only days from
11 Feb 2019 (development 2019-2021).

## Round 17: sector index day shape (added 1 Dec 2026, after round 16, before any round 17 result)

Round 16 attached one (monthly-expiry week; checked: every trade used the next month's first weekly expiry, 8-13
days away). Round 17: the day shape of Nifty Bank, Nifty Midcap 100 and Nifty IT (daily files; live: Kotak index
quotes with the day's high / low at 15:05). Method and rules as round 9.
1. Bank closes within 0.3% of its day high; 2. Bank within 0.3% of its day low; 3. Bank range under 0.8%;
4. Bank range over 2%; 5. Midcap within 0.3% of its high; 6. Midcap within 0.3% of its low; 7. IT up 1%+;
8. IT down 1%+; 9. Bank and Midcap both up 0.5%+; 10. Bank and Midcap both down 0.5%+.

## Round 18: bearish days with context (added 1 Dec 2026, before any round 18 result)

Owner (1 Dec): work on bearish-day strategies in the same format. Already failed on bearish days: plain bearish,
big fall, fall streak, bearish in fear / calm, gap down, near the 20-day low, weak close, the day after a fall, the
200-day climate split. Round 18: a BEARISH day (NIFTY -0.39% or less at 15:05) together with one context fact from
rounds 9-17. Method and rules exactly as round 9 (full grid: put / call spreads, iron condors, bought puts / calls;
loss capped at Rs 31,500 by design; both halves; luck check and same-trade note reported only).
1. in an uptrend (previous close above its 50- and 200-day averages); 2. in a downtrend (below both);
3. VIX 12-16 (previous close); 4. VIX 20+; 5. monthly-expiry week; 6. Monday; 7. 3 trading days before expiry;
8. Midcap holds up (Midcap 100 move >= NIFTY's + 0.5); 9. Bank drags (Bank move <= NIFTY's - 0.5);
10. many at the low (half the 48 large shares within 0.5% of their low); 11. VIX 5-day fall 10%+;
12. recovering close (close in the top quarter of the day's range); 13. Nifty IT up 1%+.

## Round 19: what kind of fall (added 1 Dec 2026, after round 18, before any round 19 result)

Round 18: bearish + many at the low passed with a CALL spread (a new, bearish trade); bearish + VIX 12-16 and bearish
+ monthly-expiry week passed but are subsets of attached cards with the same trade (same days, same trade), so they
are recorded as evidence, not new cards. Round 19 (bearish day, method and rules as round 9):
1. mild fall (-0.39% to -0.8%); 2. medium fall (-0.8% to -1.5%); 3. sharp fall (-1.5% or less);
4. weak breadth (25% or fewer of the 48 large shares up); 5. Bank and Midcap both down 0.5%+;
6. first fall after 2+ up closes; 7. a fall within 2% of the 52-week high; 8. VIX up 7%+ today;
9. VIX up 3% or less today (a calm fall); 10. a fall after a 5-day fall of 2%+.

## Round 20: sideways days with context (added 1 Dec 2026, before any round 20 result)

Owner (1 Dec): sideways days in the same format. Already failed: plain sideways (rounds 4-5, steps 2-3), sideways in
calm / fear (rounds 6-7). Round 20: a SIDEWAYS day (NIFTY within +-0.11% at 15:05) with one context fact, plus one
wider flat definition. Method and rules exactly as round 9 (full grid incl. iron condors; loss capped at Rs 31,500;
both halves; luck check and same-trade note reported only; a pass that is a subset of an attached card with the same
trade is evidence, not a new card).
1. in an uptrend; 2. in a downtrend; 3. VIX 12-16; 4. VIX 16+; 5. monthly-expiry week; 6. 3+ trading days before
expiry; 7. 1-2 trading days before expiry; 8. mixed breadth (40-60% of the 48 large shares up); 9. after 2+ up
closes; 10. after a fall (previous day -0.39% or less); 11. narrow range (under 0.6%); 12. wide range (1% or more);
13. flat-ish day: NIFTY within +-0.25%.

## Round 21: sideways MARKET over several days (added 1 Dec 2026, after round 20, before any round 21 result)

Round 20 attached nothing (most sideways-day situations had too few real trades). Round 21 tests a range-bound
market over several days (previous closes, plus today's bar for 7 and 10). Method and rules as round 9. ("Tight 10
days", round 14, already failed and is not repeated.)
1. 5-day span: the last 5 closes within 1.5% of each other; 2. 5-day net change within +-0.5%;
3. 10-day net change within +-1%; 4. 20-day net change within +-1.5%; 5. two flat days in a row (both within
+-0.25%); 6. 3 of the last 5 days flat (within +-0.25%); 7. inside day (today's high below yesterday's high and low
above yesterday's low); 8. low realised volatility (10-day, under 10% a year); 9. low realised volatility and VIX
12-16; 10. 20-day span under 4%.

## Round 22: sideways trade shapes (added 1 Dec 2026, after round 21, before any round 22 result)

Owner (1 Dec): a sideways strategy would be good to have. Every earlier grid sold options 1.5-4% away; the classic
sideways trades sell NEAR the price and were never tested. Round 22 keeps the rules of round 9 (conservative
development prices, loss capped at Rs 31,500 by design, both halves, all four entry variants, luck check reported)
and uses a NEW grid only:
- iron butterfly: sell the at-the-money put and call (NIFTY rounded to 50), buy the put and call 200 / 300 / 400
  points away;
- tight iron condor: sell the put and call 0.5% / 1.0% away (each combination), wings 200 / 300;
each on the nearest expiry and on the expiry after next.
Situations (sideways definitions with enough days): 1. sideways day (+-0.11%); 2. flat-ish day (+-0.25%);
3. 5-day span within 1.5%; 4. 10-day net change within 1%; 5. low realised volatility (10-day, under 10%);
6. 3 of the last 5 days flat; 7. inside day; 8. sideways day in an uptrend; 9. sideways day, mixed breadth.

## Standing rule added 1 Dec 2026 (owner): win rate

A situation is attached only if it won **90% or more** of its real-price trades (2022 - Nov 2026), on top of every
other part of the clear rule. All 17 attached situations meet it (lowest: 91.6% / 92%). Coded in
`tools/situation_search6.py` (WIN_RATE).

## Round 23: the LEFTOVER days, every direction (added 1 Dec 2026, before any round 23 result)

Owner (1 Dec): cover the leftover days in all directions, as sure as possible. `docs/SITUATION_FREQUENCY.md`: the
17 attached situations trade on 55% of days; 541 days of 2022-26 have no trade (mild move 236, bearish 132,
sideways 100, bullish 73), often because the attached trade was skipped (credit too small for the loss cap).
Round 23 tests ONLY leftover days: a day where none of the 17 attached situations gives a trade (development: the
attached trades priced with the estimates; final: real prices). Live, this is the fact "no other situation fits".
Rules: round 9's plus the owner's 90% win rate, both halves, all four entry variants, loss capped at Rs 31,500 by
design; luck check and same-trade note reported. Grid: round 7's (put / call spreads 1-4% with wings 200-500, iron
condors, bought puts / calls) PLUS round 22's (iron butterflies, tight condors). One choice per situation.
1. leftover mild up (+0.11% to +0.39%); 2. leftover mild down (-0.39% to -0.11%); 3. leftover sideways (+-0.11%);
4. leftover bearish (-0.39% or less); 5. leftover bullish (+0.39% or more); 6. leftover mild down, previous close
above its 200-day average; 7. leftover mild down, below it; 8. leftover bearish, above the 200-day average;
9. leftover bearish, VIX 16+; 10. leftover calm (move within +-0.39%), VIX under 12; 11. every leftover day.

## Round 24: VIX levels with the full history (added 1 Dec 2026, after round 23, before any round 24 result)

Round 23 (leftover days) attached nothing. Flaw found in round 11: its VIX-level situations used facts that need
252 days of history, so all of 2017 was dropped (data start Nov 2016); "VIX below 12" had 16 development days
instead of ~200. Low-VIX days are where most leftover days are. Round 24 retests VIX levels with the previous VIX
close from the full history (development 2017-2021). Rules: round 23's (incl. 90% won); grid: round 23's.
VIX 12-16 is attached already and is not retested. 1. VIX under 11; 2. VIX 11-12; 3. VIX under 12; 4. VIX 12-13;
5. VIX under 13; 6. VIX 13-14; 7. VIX 14-16; 8. VIX 16-18; 9. VIX 18-22.

## Round 25: EXPIRY DAYS (added 2 Dec 2026, before any round 25 result)

Owner (2 Dec): raise day coverage from 55% toward 90%, same loop, same rules. Finding (1 Dec): ALL 256 expiry days
of 2022-26 are uncovered, because every attached card blocks expiry-day entry; they are 21% of all days and the
largest single gap. Round 25 tests situations that happen ON an expiry day, entering at 15:00-15:25 on that day
with the next expiry (n = 1, about a week away) or the one after (n = 2). Today's expiring contracts are never
traded.
Rules: round 24's, unchanged: conservative development prices (sold x 0.8, bought x 1.3), loss capped at Rs 31,500
by design, 30+ real trades, profit at 1 and 2 points slippage, profit factor 1.2+, worst trade within Rs 31,500,
real prices found for 80%+, profit in 2022-24 AND 2025-26, **90%+ won**; luck check and same-trade note reported.
One change, forced by the situation and fixed here before the run: the four entry variants include "skip expiry
day", which on expiry-day-only situations has no trades by definition. The variant check is therefore the two
variants that exist: enter on the expiry day, all trades and one at a time; BOTH must be profitable.
Facts: the previous VIX close from the full history (as round 24), day move, 50 / 200-day averages.
Grid: round 23's (put / call spreads 1-4%, wings 200-500, strangles, bought options, iron butterflies, tight
condors). One choice per situation (highest development profit).
1. every expiry day; 2. expiry day, bullish (+0.39% or more); 3. expiry day, mild up (+0.11% to +0.39%);
4. expiry day, sideways (+-0.11%); 5. expiry day, mild down (-0.39% to -0.11%); 6. expiry day, bearish (-0.39% or
less); 7. expiry day, not bearish (above -0.39%); 8. expiry day, VIX under 12; 9. expiry day, VIX 12-16;
10. expiry day, VIX 16+; 11. expiry day, uptrend (above the 50 and 200-day averages); 12. expiry day, not in an
uptrend.

## Rounds 26 and 27: the THIRD expiry (added 2 Dec 2026, after round 25, before any round 26 / 27 result)

Round 25 attached nothing. Most leftover non-expiry days (168 of 285) have VIX under 13, where 3% out on the
nearest two expiries pays too little for the loss cap. New trade shape, never tested: the same spreads on the
THIRD expiry (about three weeks away; more premium). Real prices for a 3% / 400 put spread on the third expiry
exist on 77% of days (checked before any result; the 80%-found rule still applies per situation).
Grid (both rounds): round 23's grid with every setting moved to the third expiry (n = 3).
Rules: round 24's unchanged (incl. 90%+ won, both halves, all four entry variants, loss capped at Rs 31,500).
Facts: round 23's leftover days (no attached card gives a trade), with the previous VIX close from the full history.
Round 26 (leftover days, normal entry, expiry day skipped): 1. leftover mild up; 2. leftover mild down;
3. leftover sideways; 4. leftover bearish; 5. leftover calm (within +-0.39%); 6. leftover, VIX under 12;
7. leftover, VIX 12-13; 8. leftover, VIX 13-16; 9. leftover, VIX under 13; 10. every leftover day.
Round 27 (expiry days, enter on the expiry day as round 25, third expiry): round 25's 12 situations.
Multiple testing note: with rounds 25-27 the search has tried well over 200 situations; every pass is reported
with its luck check.

## Round 28: development on REAL prices (added 2 Dec 2026, owner-approved method change, before any round 28 result)

Owner (2 Dec): "change the code level and development level" so the system can reach the coverage target; the
other rules stay. Diagnostic (`tools/which_rule_blocks.py`): on the leftover / expiry days the setting chosen on
ESTIMATED 2017-21 prices fails on real prices, while other settings pass; the estimates pick the wrong setting.
New method, fixed here before the run:
- DEVELOPMENT = real prices 2022-01-03 to 2024-12-31 (replaces estimated 2017-21). A setting passes development
  if: 30+ trades, 90%+ won, profit at 1 AND 2 points slippage, profit factor 1.2+, worst trade within Rs 31,500,
  every year with 5+ trades profitable, all entry variants profitable, real prices found 80%+.
- CHOICE: among passing settings, the highest development profit. One choice per situation.
- FINAL (once, never seen in the choice) = real prices 2025-01-01 to Nov 2026: 20+ trades (shorter period) and
  30+ over 2022-26, 90%+ won, profit at 1 AND 2 points, profit factor 1.2+, worst within Rs 31,500, all entry
  variants profitable, real prices found 80%+. Profit in both halves follows from development + final.
- Loss capped by design (Rs 31,500); luck check (final period) and same-trade note reported.
Grid: round 23's grid on the nearest expiry, the expiry after next and the third expiry (round 23 + round 26).
Situations: 28a = round 26's 10 leftover-day situations (expiry day skipped); 28b = round 25's 12 expiry-day
situations (enter on the expiry day; variants = the two that exist, as round 25).
Attach: a clear situation becomes a card (code changes for third-expiry and expiry-day cards are made only if
something passes).

## Round 29: more leftover and expiry-day situations, real-price development (added 2 Dec 2026, after round 28,
## before any round 29 result)

Round 28's method and rules unchanged (development real 2022-24, final real 2025 - Nov 2026 once, 90%+ won,
round 28 grid). Leftover = a day where none of the 19 attached situations gives a trade (real prices), so every
card attached here also needs "no other situation gives a trade today".
29a (normal entry, expiry day skipped), leftover days: 1. mild up; 2. sideways; 3. bearish; 4. mild up, VIX under
13; 5. sideways, VIX under 13; 6. mild up, uptrend; 7. sideways, uptrend; 8. bearish, uptrend; 9. bearish, not in
an uptrend; 10. narrow range (under 0.8%); 11. wide range (0.8% or more); 12. midcap lags (Midcap 100 move 0.3+
below NIFTY's); 13. VIX up 10%+ over 5 days; 14. Friday; 15. 2 trading days to expiry; 16. 1 trading day to expiry.
29b (enter on the expiry day), leftover expiry days: 1. every one; 2. VIX under 13; 3. within +-0.39%; 4. bearish;
5. bullish; 6. above the 200-day average only (pullback); 7. below the 200-day average; 8. half the 48 large
shares at their day high; 9. half at their day low; 10. VIX 5-day fall of 5%+.

## Round 30: the last 338 days, new day-shape facts and a wider grid (added 2 Dec 2026, after round 29, before
## any round 30 result)

After 21 attached cards, 338 days of 2022-26 are left: 181 expiry days and 157 normal days. Round 28's method and
rules unchanged (development real 2022-24; final real 2025 - Nov 2026 once: 20+ trades and 30+ in all, 90%+ won,
profit at 1 and 2 points, PF 1.2+, worst within Rs 31,500, all variants, prices 80%+; luck check reported).
Leftover = none of the 21 situations gives a trade (leftover cards need "no other situation gives a trade").
New facts (all known at 15:05): yesterday's move (up / down), today's gap at the open (+-0.3%), where NIFTY
stands in today's range (upper / lower half).
Wider grid: round 28's PLUS put / call spreads 4.5%, 5% and 6% away (wings 200-500) and 1-2% away with a 100-point
wing, each on the nearest, after-next and third expiry.
30a (normal entry), leftover normal days: 1. every one; 2. within +-0.39%; 3. bearish; 4. VIX under 13;
5. VIX 13+; 6. yesterday up; 7. yesterday down; 8. upper half of the range; 9. lower half; 10. gap up; 11. gap down.
30b (enter on the expiry day), leftover expiry days: 1. every one; 2. bullish; 3. bearish; 4. within +-0.39%;
5. VIX under 13; 6. VIX 13-20; 7. VIX 20+; 8. yesterday up; 9. yesterday down; 10. upper half of the range;
11. lower half; 12. gap up; 13. gap down.

## ROI loop (added 2 Dec 2026, before any ROI-loop result)

Owner (2 Dec): ROI of 1.6% a month (whole tool on its most capital, `docs/SITUATION_ROI.md`) is too low; target 10%+
a month. Diagnostic (before this plan): while open, capital earns 2-20% a month by trade (D 20%, A 10.5%, F 9%,
E 7.5%, B 6.9%, C 6.4%, I 3.7%, G / H 2%), but most capital is idle, because ROI was measured on the peak of up
to 17 trades open at once. Rules kept: 1 lot per trade (each trade's loss capped at Rs 31,500), spreads only
(naked puts excluded: unlimited loss, heavy margin), only the attached situations' trades, paper only.
Choice on real 2022-24, test ONCE on real 2025 - Nov 2026. Acceptable (both periods): max drawdown of the
capital 30% or less, worst month -20% or better, every year profitable; win rate of taken trades 90%+.

R1 - fixed capital, best trades first. Capital C in {Rs 1, 1.5, 2, 3, 4.42 lakh}. Each day, the day's trades are
taken in order of their 2022-24 return on capital while open, while free capital (C minus wing x 65 of each open
trade) covers them; capital comes back at expiry. Choice: the C with the highest 2022-24 ROI that is acceptable.

R2 - take profit early (on R1's choice). Each day after entry, at the close (real end-of-day prices of both legs),
close the spread when buying it back costs (1 - p) of the entry credit or less, p in {50%, 65%, 80%}; the capital
comes back that day and can be used again. No price for a leg that day = hold. Same costs (1 point slippage per
leg, charges). Choice: the p with the highest acceptable 2022-24 ROI; also R1's C retuned among the same values.
Whatever the outcome, the honest ceiling is reported.

## ROI loop R3 (added 2 Dec 2026, after R1-R2, before any R3 result)

R1-R2 (docs/ROI_LOOP_RESULT.md): best acceptable 2022-24 = capital Rs 1.5 lakh, no early profit: 3.67% a month;
2025-26 once: 4.87% a month but worst month -24.7% (fails the -20% limit). Early profit did not help.
R3 adds, same rules and acceptance: (a) a STOP at the close: close the spread when the loss so far (cost to close
minus credit) reaches L x the credit, L in {none, 2, 3}; (b) trade set: all spreads, or only the five best by
2022-24 return on capital while open (D, F, A, E, B); (c) capital in {Rs 50k, 75k, 1 lakh, 1.5 lakh, 2 lakh};
(d) take profit in {none, 80%}. Choice: highest acceptable 2022-24 ROI; test once on 2025 - Nov 2026.

## ROI loop R4: fix the root causes (added 2 Dec 2026, after docs/ROI_ROOT_CAUSE.md, before any R4 result)

Root causes found (`tools/roi_root_cause.py`): (1) credit is only 3.5% of the capital a spread blocks: 400-500
point wings block capital for a nearly worthless bought option; (2) one loss = 11 wins; (3) entries with VIX under
12 keep 39% of their credit (losses eat 60%); (4) median capital in use 40% of the peak; (5) losses cluster on one
expiry (Jan 2022: 3 x trade A, Rs -76k).
R4, on the SAME situation days and SAME sold strikes (only the bought wing changes; 1 lot; loss capped):
(a) wing per trade in {200, 300, its current wing}, chosen per trade on 2022-24 by return on capital while open,
    among wings with 90%+ won and profit at 1 and 2 points; (b) VIX filter at entry in {none, skip under 12};
(c) at most N open trades on the same expiry and side, N in {none, 2}; capital in {Rs 50k, 75k, 1, 1.5, 2 lakh},
best-ROC trades first, held to expiry. Acceptance as before (drawdown 30% or less, worst month -20% or better,
every year +, 90%+ won). Choice: highest acceptable 2022-24 ROI; test ONCE on 2025 - Nov 2026.

## ROI loop R5: target 5% a month on average (added 2 Dec 2026, after R4, before any R5 result)

Owner (2 Dec): reach an average of 5% a month first. R5 combines the levers that helped (fixed capital, best
trades first, early profit at small capital) and corrects the capital: a hedged spread blocks its largest
possible loss (wing x 65 - credit), not wing x 65. Settings: trade set {best 5 (A, B, D, E, F), best 4 (A, B, D,
E)}; take profit {none, 80%}; capital {Rs 75k, 1, 1.25, 1.5 lakh}; each spread's own wing; 1 lot; held to expiry
unless the profit is taken. Acceptance unchanged (drawdown 30% or less, worst month -20% or better, every year +,
90%+ won). Choice: highest acceptable 2022-24 ROI; test ONCE on 2025 - Nov 2026; the 2022 - Nov 2026 average is
also reported.

## ROI loop R6 (owner decision 2 Dec 2026, before any R6 result)

Owner: worst allowed month -30% of capital (was -20%); other rules unchanged. Under it, R5's 2022-24 choice is
best 5 (D, F, A, E, B), take profit 80%, capital Rs 1 lakh (5.10% a month, worst month -21.3%). Tested ONCE on
2025 - Nov 2026, also reported over the whole period. Acceptance: drawdown 30% or less, worst month -30% or
better, every year +, 90%+ won.

## ROI loop R7: stop selling into a falling market, exit on a strike breach (added 2 Dec 2026, before any R7 result)

Owner (2 Dec): -50% months are too bad; improve the bad months AND the ROI, and find why trades are not regular.
Diagnosis (before this plan): March 2026, NIFTY fell 25,500 -> 22,300 day after day and put spreads were still
opened on 6, 18 and 19 Mar (two lost Rs 27-29k each, held to expiry after NIFTY went through the sold strike).
Regularity: with Rs 1 lakh 46% of the offered trades were skipped for capital (Rs 1.5 lakh: 20%); low-VIX months
(2023) had 0-2 trades because premiums fail the loss cap.
R7 settings (values fixed now, from common practice, not fitted):
- G1 falling-market guard: no NEW put spread (or iron condor) when NIFTY's previous close is below its 20-day average
  AND its 5-day change is -2% or worse; call spreads are not blocked. {off, on}
- G2 breach exit: close a spread at the close of the first day NIFTY closes beyond its sold strike (put: below;
  call: above; condor: either), at that day's real prices (no price that day = next day). {off, on}
- Trade set {best 4 (D, F, A, E), best 5 (+ B)}; take profit {none, 80%}; capital {Rs 1, 1.5, 2, 2.5 lakh}
  (capital = largest possible loss of each open spread).
Acceptance (back to the strict limit): worst month -20% or better, drawdown 25% or less, every year +, 90%+ won.
Choice: highest acceptable 2022-24 ROI; test ONCE on 2025 - Nov 2026; trades skipped for capital reported.

## Round S1: strikes set by VIX (expected move), every day (added 2 Dec 2026, before any S1 result)

Owner (2 Dec): more trades (20 a month), higher ROI, lower losses. Diagnosis: the fixed 3% strike is too close in
fear (big losses in sharp falls) and too far in calm (tiny premium, trades fail the loss cap, months with 0-2
trades). S1 sets the sold strike by the market's own expected move to expiry:
  sold put  = NIFTY x (1 - z x VIX/100 x sqrt(calendar days to expiry / 365)), rounded down to 50;
  sold call = NIFTY x (1 + z x ...), rounded up to 50; bought wing w points further out.
NIFTY and VIX at the day's close (stand-in for 15:05). Grid: z in {1.0, 1.25, 1.5, 1.75, 2.0}, w in {200, 300, 400,
500}, nearest expiry or the one after (n = 1, 2); put spread, call spread, iron condor (both); every non-expiry day
2022 - Nov 2026 (expiry days skipped). Loss capped by design (Rs 31,500); 1 point slippage per leg + charges.
Development real 2022-24: per shape (put / call / condor), keep settings with 90%+ won, profit at 1 and 2 points,
PF 1.2+, every year profitable; choose the highest return on capital while open. Final ONCE 2025 - Nov 2026 with
the same checks. Then R8 (portfolio): the attached situation trades + the clear S1 shapes, fixed capital (largest
possible loss per open spread), best return first; capital {Rs 1.5, 2, 3, 4 lakh}. Acceptable: 20+ trades a month
on average, worst month -20% or better, drawdown 25% or less, every year +, 90%+ won. Choice on 2022-24, test once.

## Round S2: frequent VIX-strike spreads as WATCH cards; slippage measured live (owner decision 2 Dec 2026,
## before any S2 result)

Owner: measure the real slippage first. Choice (from the S1 table, development 2022-24 only): settings with 200+
trades, 90%+ won, profit at 1 point, PF 1.2+, every year profitable (the 2-point check is set aside until measured);
per shape (put / call / condor) the highest return on capital while open. Final ONCE 2025 - Nov 2026 at 1 point:
90%+ won, profit, PF 1.2+, every year +. Those that pass become WATCH cards (paper only, never attached). The live
runner records their legs' real bid / ask. Measured check (fixed now): after 200+ NIFTY option-leg quotes on 10+
trading days, stress slippage = 2 x the 90th-percentile half bid-ask spread (at least 0.5 point); a WATCH setting is
attached only if it is still profitable over 2022 - Nov 2026 with that slippage, plus every other rule.

## Round X1: intraday exits (owner 2 Dec 2026: "in intraday we can gain, test it"; written before any X1 result)

Question: do exits checked minute by minute (stop a loser early, take a winner early and reuse the capital) raise
the monthly ROI of the R5 setup (best 4 attached spreads D, F, A, E; fixed capital Rs 1.5 lakh) without bigger
losses? Data: entries and held results unchanged (real end-of-day option prices). The intraday NIFTY path is real:
Kotak 1-minute NIFTYBEES x (NIFTY close / NIFTYBEES close of the previous day). There are NO intraday option
prices, so the price of each leg at a minute is MODELLED: Black-Scholes with that leg's implied volatility taken
from its REAL close price the previous trading day (VIX-based estimate when that price is missing). Puts are
checked at the minute low, calls at the minute high (the worse side). A trade with any held day missing minute
data keeps its real held result under every rule (same for all rules, so the comparison stays fair; count reported).
Rules (each checked every minute from 9:16 the day after entry to 15:29 on expiry day; exit at that minute):
  stop:  none | loss reaches k x credit, k in {1, 1.5, 2, 3} | NIFTY touches a sold strike | NIFTY within 0.5% of it
  take:  none | cost to close falls to (1 - t) x credit, t in {50%, 65%, 80%}   (capital free from the next day)
  = 7 x 4 = 28 settings, including "none / none" = the R5 baseline.
Exit cost: 1 point slippage per leg + charges. Stress: 2 points per leg AND sold legs' volatility x 1.3.
Acceptance (development 2022-24 only, both base and stress): ROI a month at least 0.5 point above the baseline,
worst month -20% or better, drawdown 25% or less, every year +, 90%+ won. Choice: highest stress ROI among those.
Final ONCE on 2025 - Nov 2026 needs NIFTYBEES 1-minute prices for 2025-26 (not yet downloaded: owner runs the
download with his key). Nothing changes in the live tool before the final test passes; modelled exit prices are
then checked against live quotes before any attachment.

## ROI loop L1: portfolio capital + richer trades only (owner 2 Dec 2026: "loop again, get more"; written before any L1 result)

Root causes not yet attacked: (1) capital is counted as the SUM of each spread's largest loss, but put and call
spreads on the same expiry cannot both lose: a broker's portfolio margin (SPAN) offsets them; (2) thin trades
(credit a small share of the capital they lock) still take capital from richer ones.
Capital rule "portfolio": for each expiry, the largest loss of ALL open spreads on it together (checked at every
strike and beyond, minus their credits), summed over expiries (no offset between expiries). ASSUMPTION to confirm
with the broker before any live use. Rule "sum" = R5 as before.
Grid: capital rule {sum, portfolio} x trades {best 4, best 5, best 6, all attached spreads A-I} (ranked by 2022-24
return on capital, as R5) x minimum credit / capital at entry {0, 3%, 4%, 5%} x capital {Rs 1, 1.5, 2 lakh} x take
{hold, 80% at a close}. 1 lot per trade, real end-of-day prices, 1 point slippage + charges.
Acceptance (2022-24): worst month -20% or better, drawdown 25% or less, every year +, 90%+ won. Choice: highest
2022-24 ROI that also beats R5 (4.13%) by 0.5 point; test ONCE 2025 - Nov 2026 under the same acceptance. Compare
with R5 final (4.9%). Trades a month reported.

## ROI loop L2 (written after L1, before any L2 result)

L1 result: portfolio capital + credit >= 5% + Rs 1 lakh, all spreads, hold: 6.11% dev, 6.37% final, worst -16.6%.
L2 pushes the same two levers further. Portfolio capital only. Grid: trades {best 5, all spreads} x minimum credit /
capital {0, 2%, 5%, 6%, 7%, 8%} x capital {Rs 75k, 1, 1.25, 1.5, 2, 3 lakh} x {hold, take 80%}. Same acceptance.
Two choices on 2022-24, each tested ONCE on 2025 - Nov 2026:
  "best ROI"  = highest acceptable ROI;
  "frequent"  = highest acceptable ROI with 15+ trades a month on average (owner wants about 20 a month).
NOTE: 2025 - Nov 2026 has now been used as the final period by several rounds; a pass here is weaker evidence than
a first-time pass. Live paper trading is the real final test.

## ROI loop L3: narrower wings (owner 2 Dec 2026: "keep looping until 10%"; written before any L3 result)

Lever: the bought wing. A narrower wing locks less capital per trade; the credit falls less than the capital, so
credit / capital can rise. Portfolio capital (L1 rule), all attached spreads, hold.
Grid: wing {each card's own, 300, 200, 100 points} x minimum credit / capital {0, 5%, 8%, 10%, 12%} x capital
{Rs 75k, 1, 1.25, 1.5 lakh} x priority on a day {2022-24 return-on-capital rank, highest credit / capital first}.
Acceptance (2022-24): worst month -20% or better, drawdown 25% or less, every year +, 90%+ won, AND still profitable
with 2 points slippage per leg (narrow wings pay the same slippage on less credit). Two choices tested ONCE on
2025 - Nov 2026: "best ROI" and "frequent" (15+ trades a month). Same caution: the final period is reused.
Stopping rule for the loop: stop when a round's best acceptable development ROI does not beat the previous round's
by 0.5 point, and report the honest ceiling.

## Round W1: cut the worst months (owner 2 Dec 2026; written after docs/WORST_MONTH_STUDY.md, before any W1 result)

Study: the worst months come from put spreads 3% away (cards A, B; A's 500-point wing loses about Rs 29-31k) in
4-7% falls, and from STACKING: new put spreads opened while earlier ones were already losing (Mar 2026, Feb 2022).
Fixes (each alone, and F1+F2, F1+F4, F1+F2+F4), on both setups L1 best (credit >= 5%, Rs 1 lakh) and L2 frequent
(no filter, Rs 1.5 lakh); portfolio capital, hold:
  F1 no stacking: no new spread on a side (put / call; a condor is both) while an open spread on that side is losing
     at the last close (real cost to close above its credit).
  F2 trend: no new put spread when NIFTY closes below its 20-day average (F2b: also no new call spread above it).
  F3 at most 1 open spread per side.
  F4 card A with a 400-point wing instead of 500.
Acceptance (2022-24): worst month at least 3 points better than the same setup without the fix AND ROI a month no
more than 0.5 point lower, 90%+ won, every year +. Choice: the acceptable fix with the best 2022-24 worst month (ties:
higher ROI), per setup; tested ONCE on 2025 - Nov 2026 (which holds the worst month, Mar 2026). Same caution as
before: the final period is reused.
