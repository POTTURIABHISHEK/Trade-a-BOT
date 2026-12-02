# Project status (updated 30 Nov 2026)

**The tool cannot trade and does not give trade suggestions yet.** No broker, live price feed, news source or AI is connected.

## Long term deciding factors (2 Dec 2026)

Plan `docs/LONG_TERM_FACTORS_PLAN.md`; test `docs/LONG_TERM_FACTORS_TEST.md`; code `long_term/*_factors.py`.
- Each share page shows a factor readout: 8 technical, 10 fundamental, 3 management-call, 2 news factors, each with
  its figure, side (supports / against / neutral / not known) and reason; call and news factors quote what was said.
- Fundamentals and call transcripts: no permitted source yet, so not known (read from files once saved).
- Draft technical rule tested on 2017-2024: **not passed**. Trend, 12-month strength, near the 1-year high and no
  restrictions were consistent; low swing and small falls went with worse results. **No verdict is shown.**
- Portfolio backtest Dec 2017 - Nov 2026 (`docs/LONG_TERM_BACKTEST.md`, research only): draft rule Rs 100 -> 405
  (+17.0%/yr, worst fall -22.8%) against NIFTY Rs 243 (+10.5%/yr) and all eligible shares Rs 252. The gain came from
  avoiding the 2018 fall; no edge over all shares in 2021-24; behind NIFTY in 2025-26 (+0.7%/yr against +4.3%).
- Strategy search (`docs/LONG_TERM_STRATEGIES.md`): concentrated momentum +19-25%/yr 2018-26 against NIFTY +10.5%,
  but behind NIFTY in 2025-26; walk-forward choice not ahead of NIFTY in 2025-26. Next: quality filter (needs results
  source), then paper tracking.
- Target loop (90% win, 60%/yr; `docs/LONG_TERM_TARGET_LOOP.md`): **not met**. 90% win only with +11%/yr; best
  setting (momentum top 10, 6-month hold) +24.8%/yr dev, **+20.9%/yr on 2023-26 once** (NIFTY ~+9%), 54% win, worst fall -41%.
- Loss study (`docs/LONG_TERM_LOSS_STUDY.md`): a few 30%+ collapses make about half the loss; gains given back.
  Fix (20% trailing stop, skip stretched or very jumpy shares, NIFTY filter) on 2023-26: worst fall -41% -> -24%,
  ROI +20.9% -> +14.8%/yr. Company events are the next gap: results and news checks.
- Paper trading (owner, 2 Dec 2026; plan section 13): `long_term/paper_long_term.py`, momentum top 10, skip swing
  over 60%, 6-month hold, Rs 1 lakh paper, first buys at the 30 Nov 2026 close. **Waiting for NSE daily files from
  30 Nov 2026 on**. Replay from Jan 2023 matches the backtest exactly. Shown on the Long term page (Paper trading
  panel, `/api/longterm/paper`, login needed).
- NSE daily download (owner, 2 Dec 2026): `tools/download_nse_daily.py` / `Download NSE Daily.bat` adds each
  missing weekday's shares file and NIFTY / India VIX rows from NSE's public archive, with checks; tested with
  made-up files only until first run.

## Long term section: information screen (1 Dec 2026)

Plan `docs/LONG_TERM_PLAN.md`; check `docs/LONG_TERM_DATA_CHECK.md`; code `long_term/`; `Build Long Term Facts.bat`.
- Dashboard Long term now shows real facts from saved files for every share (funds later): returns over 1/3/5/10 years
  beside NIFTY, year by year with dividends (2016-2024), largest fall, price swing, traded value, growth chart,
  warnings. Search, filter and sort by a fact. **Information only: no score, rank or suggestion.**
- Figures crossing an unexplained price break (unrecorded split, demerger) say "not known". Most breaks after 2024
  need NSE's 2025-2026 company-action file (owner download, as for 2016-2024).
- Not known yet: company results, profit, debt, ownership (no permitted source). 2025-26 is now seen on this screen,
  so a future long-term selection rule needs its final check on later days.

## Bearish-day strategy loop (1 Dec 2026)

Plan `docs/BEARISH_95_PLAN.md`; log `docs/BEARISH_95_LOOP_LOG.md`; result `docs/BEARISH_95_RESULT.md`
(`tools/bearish_loop.py`; call prices estimated, calibrated on 2022-24 real call closes).
- 7 rounds on development; only naked call selling (2-3% above NIFTY) passed 95% there.
- Final 2025-26 (once): naked call 2% above **94.3% won**, Rs +18,923, worst **Rs -50,228**; bear call spread 84.3%,
  Rs -2,584; share shorting 47.8%, loss. **95% not reached.** The bearish call adds about 1 point over selling every day.
- Share-shorting loop (`tools/bearish_share_loop.py`, `docs/BEARISH_SHARE_LOOP.md`): entry at the call has a perfect-exit
  ceiling of about 70% (move already made, costs 0.175%). 7 entry rounds; best (short on a break of the day's low)
  78% won in development, **58% won, Rs -8,264 in 2025-26** (second use of those days). **Fails.**

## Climate test over 10 years (1 Dec 2026)

- `tools/climate_test.py` / `tools/climate_search.py`, plan `docs/CLIMATE_TEST_PLAN.md`, result
  `docs/CLIMATE_TEST_RESULT.md`. Dec 2016 - Nov 2026; day type from the close move (matches the in-day call 89% bullish,
  84% bearish, 66% sideways); estimated option prices before 2022 (they ran 12-38% below real on 2022-26), real after.
- Bullish naked puts 2% / 1% keep status (8 / 9 of 10 years profitable) but COVID-crash single trades of about
  Rs -84,000 / -90,000 (estimated) and losing years 2018 and 2026. Bull put spread 1% / 800 **detached** (2018).
- Bearish and sideways: no rule clear over 10 years, with or without a 200-day-average climate split. Stand aside.
- Rounds 6-7 (`tools/situation_search6.py`): nine situations beyond the day type (big fall / rise, fall streak,
  bearish in fear / calm, quiet up / down, sideways in calm / fear), two expiries, loss capped by design. **One new
  clear situation attached: quiet up -> put spread 3% / 500, expiry after next** (`nifty_quiet_up_put_spread_3pct_500`,
  tested; thin edge, PF 1.35). The other eight: stand aside. The live runner now runs the situation check every day
  at 15:05 (move situations need no in-day call). Loop stopped: 2022-26 real prices are used up.
- Round 8 (owner: at least five situations, within the rules): 13 day-shape situations (gaps, range, streaks,
  20-day high / low, VIX change), clear rule + profit in both 2022-24 and 2025-26. **Two more attached: narrow range
  and rise streak** (same put spread 3% / 500 trade). **Five situations attached in total.** The check says ONE TRADE
  when several fit with the same legs; the runner passes Kotak's day high / low at 15:05.
- Rounds 9-17 (owner: 10 NEW situations within the rules): 89 situations tested (breadth, sectors, calendar, trend,
  VIX level / change, the day after, large-share breadth and shape, volatility premium, sector day shape). **10
  attached** (tested): midcap leads, bank leads, 3 days before expiry, Monday, uptrend, VIX 12-16, many at the high,
  VIX 5-day fall, monthly-expiry week, IT up 1%+. Only two trades among them (put spread 3% / 500 expiry after
  next; 3% / 400 nearest). 15 situations attached in total. Kotak names for the Midcap 100 / Bank / IT quotes are
  not yet checked live.
- Rounds 18-19 (owner: bearish days, same format): 23 bearish-day situations. **Two attached:** bearish + many at the
  low -> CALL spread 3% / 400, expiry after next (the first clear bearish trade); first fall after 2+ up closes ->
  put spread 3% / 400. Bearish + VIX 12-16 and bearish + monthly-expiry week were clear but are subsets of attached
  cards (evidence only). 17 situations attached in total.
- Rounds 20-21 (owner: sideways, same format): 23 sideways situations, **no new card** (too few real trades, or a
  subset of the VIX 12-16 card with a 57% luck check). On 92% of sideways days at least one attached day situation
  holds. Sideways loop stopped.
- Attached now: `nifty_put_sell_2pct` (paper) and `nifty_put_sell_1pct` (tested), bullish days only.

## Sideways days (1 Dec 2026)

- `tools/sideways_loop.py` rounds 4-5 (252 settings, real prices, clear + robustness rule): round 4's choice lost
  Rs -6,151 on 2025-26; round 5 (stricter: 45+ trades, each year profitable) lost at 2 points per fill. **No clear
  sideways situation: stand aside.** Loop stopped (round 5 declared last).

## News segment (1 Dec 2026)

- `src/abhi_trader/sources/news_feeds.py` + `tools/news_check.py` (Live Day Check option 10; Live Paper Day at each
  checkpoint): 11 RSS feeds (8 media incl. Google News global cues, RBI, SEBI), titles only, GET without a key.
  Every headline saved once with first-seen time, score, the exact words that scored it and relevance tags
  (market / nifty / stock / position / official / global). The news view (tone since the previous close) is shown
  and saved to `data/news_live/news_views.csv`. **It changes no decision** until the test in `docs/NEWS_PLAN.md`
  passes. Known weakness: a word list (e.g. "gold eases" scored positive).
- News -> stock check (`tools/news_stocks.py`, option 11 / Live Paper Day): news finds stock candidates, the day call
  must agree and a tested stock situation must fit; TRADE only if all three, else WATCH. No stock situation is
  tested, so all WATCH; each candidate's price when found and at the close is recorded as evidence.
- GDELT hourly tone history 2022-2026 downloading (`tools/gdelt_news_history.py`, throttled, resumable); the test
  (`tools/news_history_test.py`, Q1-Q3 fixed before results) runs when it finishes.
- Live Paper Day no longer fetches anything from NSE (terms): contract numbers from Kotak's public F&O file; today's
  prices saved from Kotak's quote at 15:46; missing days must be typed (option 1).

## Live Paper Day with Kotak quotes (1 Dec 2026)

- `Live Paper Day.bat` / `tools/live_paper_day.py`: runs the day on paper by itself, read-only (GET quotes only, no
  order code). Key typed hidden in the owner's window, never saved. Fills missing days from NSE's public index file,
  reads option contract numbers from NSE's F&O file, checks the data flow (NIFTY, VIX, one option), runs the in-day
  check at each checkpoint, the situation check at 15:05 with real bid/ask, and logs every quote with its spread to
  `data/live_day_check/live_quotes.csv` (live slippage evidence). Tested with made-up replies only; not yet run on Kotak.

## Live paper from 1 Dec 2026

- Situation check (Live Day Check option 8, 15:00-15:25) asks "is today an expiry day?" (fact
  `market.today_is_expiry`; bullish situations never enter on an expiry day) and the next expiry after today.
- Bearish days: stand aside; the detached bear call spread 2% / 500 is paper-recorded as **WATCH ONLY** (not a
  situation) for live evidence. Option 9 scores situations and watch entries separately.
- Before the first live check the owner types 30 Nov prices (option 1); saved prices end 27 Nov.

## Bearish loss reduction and robustness (1 Dec 2026)

- Owner accepted the bear call spread 2% / 500's worst case (~Rs -31,000) and asked to reduce it first.
  Rounds 2-3 (`tools/situation_loop2.py`): a 2x-credit stop cut the worst loss to ~Rs -13,000 in every test but lost
  money in 2 of 3 tests: not clear.
- Robustness check: the spread's development profit came from one entry sequence that skipped 4 Jun 2024 (Rs -27,808);
  3 of 4 entry-rule variants lost in 2023-24. **Not clear, detached.** Bearish days: stand aside.
- The three bullish situations passed it (12 of 12 variants profitable in both periods). Clear rule now also needs
  all four entry-rule variants profitable (`situation_loop.robust`).

## Situations on real prices (1 Dec 2026)

- `tools/situation_loop.py` (`docs/SITUATIONS_REAL_PLAN.md`, `docs/SITUATIONS_REAL_RESULT.md`): 7 families, 1,432
  settings, REAL end-of-day option prices only, chosen on Apr 2023-2024, checked once on 2025-26.
- **Clear and attached:** naked put 1% below (2025-26: 91.2%, Rs +132,779) and bull put spread 1% / 800 (91.2%,
  Rs +70,170), plus the earlier naked put 2% below: three bullish situations, entry 15:00-15:25, no expiry-day entry.
- Bearish: bear call spread 2% / 500 profitable (Rs +19,308) but worst Rs -31,202 > owner's Rs 5,000 cap: not attached.
  Sideways (strangle, condor) and bought puts: not clear.

## Only clear strategies attached (1 Dec 2026)

- Owner: do not attach a strategy that is unclear. `tools/real_price_check.py` (`docs/REAL_PRICE_CHECK.md`) re-tests
  every card with REAL end-of-day option prices (no estimates), 2022-24 and 2025-26, also at 2 points per fill.
- Clear: naked put 2% below (96.8%, Rs +61,882 on 2025-26) - **the only attached situation** (paper); naked call 2%
  above (96.4%, Rs +62,225) - clear on profit but **paused** (no loss cap vs the owner's Rs 5,000 bearish cap).
- Not clear, detached to `src/abhi_trader/strategies/not_clear/` (never read): both bull put spreads (lost on
  2025-26 with real prices) and the bear call spread 1.5%/50 (lost in both periods).
- Code guard: the situation check attaches a card only if `evidence.real_price_clear = true`. Bearish days: stand aside.
- Estimates vs real (2025-26): real puts ~4-12% and calls ~5-34% above the estimates.

## Bearish round 4: profit with a capped loss (1 Dec 2026)

- Owner's new bearish goal: profit, worst trade Rs -5,000 or better, 75%+ won. `tools/bearish_loop4.py`,
  `docs/BEARISH_ROUND4.md`: capped bear call spreads (with early exit), bought puts, bear put spreads.
- The cap works (worst trade under Rs 5,000), but **no bearish trade made money on 2025-26**: best capped spread
  break-even (89.2% won, Rs -40); puts made money in 2022-24 and lost in 2025-26. Loop stopped.
- Code: on a bearish call the situation check now says **STAND ASIDE** by default and paper-records the capped
  candidate `nifty_bear_call_spread_1_5pct_50` (max loss Rs 3,250). Naked call card **paused** (no cap).

## Bearish rounds 2-3 and the bearish situation (1 Dec 2026)

- `tools/bearish_loop2.py`, `docs/BEARISH_95_ROUND2.md`: wide bear call spreads (0 of 216 passed development; chosen
  setting 90.6% won, Rs -43,806 on 2025-26) and selling into a bounce (0 of 72). **95% not reached; loop stopped.**
- Card `nifty_call_sell_2pct` (naked call 2% above on a bearish call; 96.4% / 94.3%, worst Rs -50,228), status
  **tested**. Rule cards now allow direction "sell_call" (strike_above_percent); the situation check prices calls.
- Bullish cards moved to status **paper** (owner approved paper trading, 1 Dec 2026). No card is approved for money.

## Situation check (1 Dec 2026)

- Two more cards, both **tested, not approved**: `nifty_bull_put_spread_2pct_800` (one at a time, credit Rs 300+;
  development 100% of 54, 2025-26 93.5%) and `nifty_bull_put_spread_2pct_800_s2` (one at a time; 95.4% / 88.0%).
- `tools/situation_check.py`, Live Day Check options 8-9, separate from the day-nature checks: each option card is a
  situation; the check says which fits now, the strikes, credit and most it can lose, and keeps PAPER entries settled
  at expiry (`data/live_day_check/option_setups.csv`). Real typed option prices are recorded when given.

## Bullish round 2 and the put card (1 Dec 2026)

- `src/abhi_trader/strategies/approved/nifty_put_sell_2pct.toml` added: status **tested, not approved** (breaks limits).
  Rule cards now allow direction "sell_put" with an [option] section; make_suggestions skips option cards (not built).
- Round 2 (`tools/bullish_loop2.py`, `docs/BULLISH_95_ROUND2.md`): spreads up to 100% in development but 88.0% (rule's
  choice) and 93.5% (best, information only) on 2025-26; share buys 0 of 54 profitable. 95% not reached. 643 tests pass.

## Bullish-day strategy loop (1 Dec 2026)

Plan `docs/BULLISH_95_PLAN.md`; log `docs/BULLISH_95_LOOP_LOG.md`; result `docs/BULLISH_95_RESULT.md`. Option entry
prices estimated (`tools/option_price_estimate.py`, calibrated on 2022-24 real put closes).
- Buying after a bullish call: NIFTY closes above the call price only 53%; share buying best 63% won in 2025-26, a loss.
- Bull put spread: best 88% won (2025-26, Rs +15,157, worst -12,155). Fails 95%.
- Naked put 2% below, held to expiry: 95.7% won, Rs +92,030 (2025-26, estimated prices), BUT the same trade on every
  day wins 94.6% (call adds 1-3 points), up to 4 open at once (margin several lakh), worst -23,828 vs Rs 300 limit,
  loses if premiums are 20% lower. Not usable within Rs 60,000 and approved limits. Owner decision needed.

## Live in-day check (built 1 Dec 2026)

"Live Day Check.bat" options 6-7 (`tools/in_day_check.py`, rules `docs/IN_DAY_CHECK_PLAN.md`, version in-day-1).
At 10:15 ... 15:15 the owner types the real NIFTY 50 value; the tool says WAIT or makes one final call. Counted only
within 10 minutes after a checkpoint. Judged at 100 counted calls: pass = 95+ right and calls on 30%+ of checked days.
No orders, no connection. Saved prices end 27 Nov: type 30 Nov and 1 Dec (option 1) before the first check. 635 tests pass.

## In-day 95% loop (1 Dec 2026)

Owner asked for 95% with any change allowed. Changed question: every 15 minutes the check waits or makes ONE final call.
Plan `docs/INTRADAY_95_PLAN.md`; log `docs/INTRADAY_95_LOOP_LOG.md`; final `docs/INTRADAY_95_FINAL.md`;
trading `docs/INTRADAY_95_STRATEGY_RESULT.md`. Intraday NIFTY rebuilt from 48 large shares (`tools/intraday_nifty_copy.py`,
label = NIFTY on 92.3% of days).
- Development (Oct 2022-2024): all 11 rounds reach 95%; chosen "move so far" = 95.8% right on 73% of days.
- **Final 2025-26 (once): 93.0% right on 79% of days, average call 13:02. Pass rule (95%) NOT met.** Misses are
  mostly days closing within 0.1% of the line (71% right), where the 48-share copy is least exact.
- Trading in the call's direction after the call: every setting lost; 2025-26 Rs -29,234 (289 trades, 33% won).

## Pre-open 90% loop (1 Dec 2026)

Owner's target: direction called before 9:15, 90% right; strategies 90% won **and** profitable; 2025-26 used once.
Plan `docs/PREOPEN_90_PLAN.md`; log `docs/PREOPEN_90_LOOP_LOG.md`; strategies `docs/PREOPEN_90_STRATEGY_RESULT.md`.
- 13 rounds (gap rule, logistic, boosted trees, blend; price, sector, VIX, breadth, calendar inputs): best 53.7% of all
  days right in development (2018-24). Final 2025-26 once: **56.1%**. Old labels: 34%. **90% not reached.**
- Only the surest 2% (development) to 14% (2025-26) of days reach 90%: mostly large-gap days.
- Strategies on those calls (180 settings, NIFTYBEES): 0 reached 90% won, 0 profitable; 2025-26: 44% won, Rs -3,990.
- 2025-26 is now spent for this question.

## Latest (30 Nov 2026)
Where this section differs from the older 29 November sections below, this section is current.

| Work | State | Proof or what is open |
|---|---|---|
| Old strategy retest, 2022 to 2024 | Finished: **0 of 105 passed** | `OLD_STRATEGIES_TEST_RESULT.md`, `OLD_STRATEGIES_MONTHLY_ROI.md` |
| Breakout refinement, 2022 to 2023 | Finished: **original, A to H and X all failed**; 2024 not used. By the stop rule, refining it ends here | `ORB_REFINEMENT_RESULT.md` |
| Refinement of six old strategy groups | Finished: **0 of 48 passed**; groups closed | `ALL_STRATEGIES_REFINEMENT_RESULT.md` |
| Loss study, 2022 to 2023 | Finished. It explains past losses; it proves no fix | `LOSS_STUDY_RESULT.md` |
| Four loss patches, 2022 to 2023 | Finished: **0 of 28 passed, 0 met 8% a month**; 2024 not used; patches closed | `LOSS_PATCH_RESULT.md` |
| Swing test (Round 1 of the target search) | Built; **not run on real prices** | Needs NSE company records and confirmed Kotak delivery charges (`SHORT_TERM_TEST_PLAN.md`) |
| IPO analysis tool | Built; ends in APPLY or DENY. Not tried on a real prospectus; not tested on past IPOs | `IPO_ANALYSIS_PLAN.md` |
| Five market section screens | Built: type check passed, 25 screen tests passed. Status text only, no market figures | `MARKET_SECTIONS_PLAN.md` |
| Future-data check, old intraday rules | 39 days, 149 versions: **no entry or checked exit changed**; both cheating rules caught. Not a proof for other days or engines | `FUTURE_DATA_CHECK_RESULT.md` |
| Older Kotak history check | Built, tested with made-up replies; **not run on Kotak** | Owner runs `Check Older Kotak History.bat` |
| Platform gaps and gap segments | Written | `PLATFORM_GAPS.md`, `GAP_SEGMENTS.md` |
| Day types 2022-2024 | Rebuilt 1 Dec after the index gap fill: 739 days: 36 high volatility, 162 bullish, 29 bearish, 216 sideways, 296 unclear; 31 bullish days later reversed (known only during the day) | `DAY_TYPES_2022_2024.md` |
| Bullish days, buys only (1 Dec) | **Failed: 0 of 145 versions** met marks 1-4 on 2022-2023; 2024 not run. The gap fill left the bullish days unchanged, so the result stands. Loss per trade and daily stop limits not simulated | `BULLISH_DAYS_RESULT.md`, `DAY_TYPE_TEST_PLAN.md` |
| NIFTY / VIX gaps (1 Dec) | **Fixed.** Weekend special sessions not required (owner decision); 4 NIFTY + 18 VIX weekdays filled from NSE CSVs (downloaded in owner's browser, owner approved). Agreement: NIFTY 139 shared days 0.000%, VIX 643 days max 0.047%; 2 broken NSE rows set aside. Originals kept in `index_sector_and_vix/originals/`. Volatility unknown **83.3% to 10.2%** (rest = first year, too little history); direction blocked by data **25.1% to 0%**; 27 Nov 2026 now bullish / normal | `INDEX_GAP_FILL.md`, `MARKET_CONDITION_HISTORY.md`. Bullish-day test started before the fill; checked after it ended: the 162 bullish days are identical. Day list rebuilt |
| Corporate actions 2016-2024 (1 Dec) | **Loaded.** 9 NSE equity files in `data/corporate_actions/` (downloaded in owner's browser, owner approved): 644 split/bonus, 307 rights/demerger lines, 0 unreadable. Two reader bugs found on real data and fixed (same-day bonus + split counted once; dividend amount read as face value). Splits vs real ex-date price move: **552 of 566 match**; 14 listed, not corrected | `CORPORATE_ACTIONS_CHECK.md`. Swing test now blocked **only** by unconfirmed Kotak delivery charges |
| Kotak delivery charges (1 Dec) | **Confirmed by owner**: brokerage 0 on delivery (Rs 10/order intraday & F&O), STT 0.1% both sides, stamp 0.015% buy, NSE 0.00307% + SEBI Rs 10/crore, GST 18%. DP charge per sale not confirmed: Rs 25 kept as a cautious figure | `config/swing_test.toml` |
| Swing Round 1 (1 Dec) | **Run once on real, split-adjusted prices: FAILED.** 0 of 6 versions met the target on 2017-2021; best average month +0.72% (1B), largest falls Rs 10,500-42,300; 2022-2024 not run, as the plan says | `SHORT_TERM_RESULT.md` |
| Bullish-day intraday test (1 Dec) | **FAILED.** 0 of 145 versions met marks 1-4 on 2022-2023; best +0.9% a month; luck check found a 'winner' in 6 of 200 random day lists. Day labels rebuilt afterwards with filled VIX: the listed bullish days did not change (122 listed in 2022-23, of which 120 were test days) | `BULLISH_DAYS_RESULT.md`, `DAY_TYPES_2022_2024.md` |
| Intraday brokerage (2 Dec) | **Flat Rs 10 per order** (owner: Kotak intraday and F&O), replacing "lower of Rs 10 and 0.05%" in `config/orb_test.toml`. Orders under Rs 20,000 were charged too little before (up to ~Rs 10 per trade). Earlier intraday results (all fails) used the old rule. The ORB plan's approval fingerprint no longer matches: **owner must re-approve** before it runs again | `backtesting/trading_costs.py` |
| Dividends and split check (2 Dec) | Dividends now read (`load_dividends`): 11,094 stock-days 2016-2024; 17 of 17 large dividends match the price fall. Split check also compares the close: **559 of 565 match**; DVL 2021-08-05 'Bonus 1:2' left out after a hand check (price never moved; `data/corporate_actions/not_applied.toml`). Round 1 (swing) left dividends out, as its plan said; not rerun | `CORPORATE_ACTIONS_CHECK.md` |
| NIFTY / VIX 2016 (2 Dec) | 221 days of 2016 added to both files from NSE (owner's browser); agreement NIFTY 168 days 0.000%, VIX 686 days max 0.047%. Volatility now known from 10 Jan 2017 | `INDEX_GAP_FILL.md`, `MARKET_CONDITION_HISTORY.md` |
| Day-nature checklist (1 Dec) | Owner's 15 groups plus 5 added (weekend carry-over, share events, data health, rule changes, named global items) and a five-step double check. **Proposed; not built; no factor proven** | `DAY_NATURE_CHECKLIST.md` |
| Factor test 1 (1 Dec) | Owner said "approve day checks". Rules written **before results** for weekend gap, share strength and daily range (find 2017-2021, check 2022-2024). **Waits for approval; not run.** Step 0 (NIFTY open check against the NIFTYBEES fund) **failed**: differs on 47.4% of days. A later comparison with large shares suggests the fund is the poor reference; NSE index files are needed | `FACTOR_TEST_PLAN.md` |
| Day segments 2017-2024 (1 Dec) | 1,975 days labelled by seven segments (plus expiry from 2022); 1,747 complete (VIX state needs a year of history). **No outcomes; nothing proven.** All seven joined: 745 mixes, none with 100 days | `DAY_SEGMENTS.md` |
| Day-type cross-check 2017-2024 (1 Dec) | Labels worked out twice: **1,975 of 1,975 agree**. Bullish ended up 40% of the time (all days 41%); bearish 45% up / 45% down; sideways stayed flat 28% (all days 27%); high volatility had a big swing 90% (63 of 78 outside 2020). 2 of 24 reversal facts passed, both opening weakness already inside the day's change; after the open they did not show more falling | `DAY_TYPE_CROSS_CHECK.md` |
| NIFTY price check (1 Dec) | 0 broken rows and 0 missing NSE weekdays 2017-2024; **closes 2022-2024 agree** with the options file (121 index values, 0 outside 0.10%; 739 call/put levels, 0 outside 0.50%). Open/high/low and 2017-2021 closes still not confirmed | `INDEX_PRICE_CHECK.md` |
| Three-way day labels (1 Dec) | Direction shown as not known; old trend kept as past trend; size warning strong + take care: catches **47% of big swings (was 27%)**, right 48% (was 75%; any day 25%). Found on these years, not tested on new days; **no gain in 2024** (27% against 24%). No trading rule uses it | `DAY_LABELS_THREE.md` |
| Day book, why days went (1 Dec) | 501 matched, 767 not matched, 707 no call; every day has HOW it moved, cause recorded as not known. 2 of 20 facts passed: the opening-gap one is mostly the gap itself (after the open only 4-5 points more); **after a 1%+ NIFTY day, a big swing came 31-33% of the time against 18%** (catches 27% of unflagged big-swing days; not used in any rule) | `WHY_DAYS_WENT.md`; `data/quality_results/day_book_2017_2024.csv` |
| Day-label scorecard 2017-2024 (1 Dec) | Direction calls on 1,091 days: **34% right, the same as random guessing (34%)**. High-volatility flag: right on 75% of 177 days (chance 25%) but caught only 132 of 494 big-swing days. Suggested: keep direction, size and path as three separate labels (**proposed, not approved**) | `DAY_LABEL_SCORECARD.md` |
| 9:45 check (1 Dec) | **Finished: 0 of 18 passed** on 2022-2023, so 2024 was not used. 8 questions had enough days (none reached the mark), 8 had too few, volume (2) practically never occurred. Ordinary days' rest-of-day move averaged -0.13% | `MORNING_CHECK_RESULT.md`, `MORNING_CHECK_PLAN.md` |
| Live day-nature check (1 Dec) | Built; rules and pass mark fixed first; **no call recorded yet**. Typed prices only, no connection, no suggestion; direction always "not known"; judged after 120 counted days | `LIVE_DAY_CHECK_PLAN.md`; `Live Day Check.bat` |
| Python tests | 626 passed on 1 Dec (with the live checker) | `python -m pytest -q` |
| F&O daily test, 2022 to 2024 | 1 of 54 met the profit marks; judged **not tradable** (unlimited risk, more money needed than available) | `FNO_DAILY_TEST_RESULT.md` |
| F&O refinement, 2022 to 2023 | **0 of 16 passed** | `FNO_REFINEMENT_RESULT.md` |
| Kotak F&O data check | Built, tested with made-up replies; **not run on Kotak** | Owner runs `Check Kotak FnO Data.bat` |
| Long test runs | Finished months are saved; a fully saved pass is not reloaded. An unfinished pass still reloads earlier prices | `Run Strategy Refinement.bat` runs outside Claude Code |
| Kotak data use | Owner reports that customer care allows **personal use only** (verbal; no written reply on file) | `STAGE_1_FINDINGS.md`, section 4c |

**No strategy is approved, so none may give a suggestion.** The results for 2025 and 2026 have not been used to judge any strategy.

**Open for the owner:** run the F&O data check in market hours; confirm the Kotak F&O taxes and fees and the DP charge per sale (brokerage confirmed 1 Dec 2026); re-approve the intraday plan (charges changed); ask Kotak for the data-use answer in writing; decide weekly and monthly loss limits; replace the key that was posted in chat, if not already done.

**Order of delivery (approved 28 Nov 2026):** trade **suggestions first**, which you place yourself; **automatic orders later**.

## Stages
Each stage starts only when the owner says so. The full plan is in section 20 of `ARCHITECTURE.md`.

| Stage | What | State | Proof or what is open |
|---|---|---|---|
| 0 | Discussion and architecture | Done | Approved by the owner |
| 1 | Check blockers | **Open** | `STAGE_1_FINDINGS.md`: Kotak eligibility, Upstox decision, data-use terms, options data, news sources |
| 2 | Foundation | Built on this PC | Tests pass with SQLite on Windows. PostgreSQL and Linux not run |
| 3 | Sources and data quality | **Partly built** | Saved-file readers, data gate and quality report are built. Live and downloading connectors are not |
| 4 | Technical analysis and market condition | Built on this PC | Tested with made-up prices; direction and volatility run on saved history (`MARKET_CONDITION_HISTORY.md`). Rule numbers are proposed |
| 5 | Backtester and strategies | **Partly built** | Opening range test: engine, full download, loading and run record, tested with made-up data (`ORB_TEST_PLAN.md`). Needs the full download. No corporate-action record |
| 6 | Risk, sizing, suggestions, protection rules, pretend broker | **Partly built** | Core built; drills pass with a pretend broker (section "Decision path and stage 6"). Real order sending is not built |
| 7 | News and AI | Not started | |
| 8 | Controller, dashboard, reports | **Partly started** | Dashboard on this PC: password login, real Stop switch, System screen, 3D design page; trades and suggestions are still sample data. No authenticator login, HTTPS, Close All, controller or reports |
| 9 | AWS and paper trading | Not started | |
| 10 | Small real trades, **placed by you** from suggestions | Not started | Needs paper results and your written approval |
| 11 | Full limits; automatic orders considered here or later | Not started | Automatic orders need eligibility, order-rule checks and a separate approval |
| 12 | Index option buying | Not started | Needs intraday options data |

## Stage 3: what the saved data showed
Full figures are in `DATA_QUALITY_REPORT.md`.

| Data | Result | What it means |
|---|---|---|
| NSE daily files | 2,702 files read; no impossible or repeated rows found | The best base, but not shown to be adjusted for splits or bonuses |
| 15-minute and hourly sets | Many files have opening or closing prices outside the candle's range; the 15-minute sets also have negative volumes; all end before the newest NSE day | Not ready for strategy tests |
| Per-stock daily sets | Gaps, including weekend special sessions; some large unexplained moves; some broken rows in the widest set | Check before use |
| Recorded quotes | 10, 23 and 24 Nov have no buy or sell prices and no usable update time | Do not use those three days |

No per-stock price file passed every whole-history check. A file can still be usable for a shorter period; that has to be checked for each use.

## Stage 3: what is left
| Left to do | Waiting for |
|---|---|
| Kotak live prices | Kotak answers and access |
| 5-minute history download | Upstox decision and its data terms |
| Company filings, news, global markets | Choosing sources whose terms allow our use |
| Official holiday and special-session calendar | A permitted source |
| Dated splits, bonuses and other corporate actions | A permitted source |
| Options data checks | Suitable options data |

## Stage 4: what the saved history showed
**Updated 2 Dec 2026:** NIFTY and VIX are complete for every NSE weekday from 1 Jan 2016 (gaps filled 1 Dec, 2016 added 2 Dec, `INDEX_GAP_FILL.md`). Volatility is unknown only on 2016 to 9 Jan 2017 (the first year of history it needs); direction is never blocked by data. The newest saved day (27 Nov 2026) is bullish, normal volatility. Before 1 Dec, volatility was unknown on 83% of days and direction blocked on 25%.
Without checking gaps (comparison only), direction was unclear on 40% of days, and its label changed 474 times in 2,480 days.

**Decided 1 Dec 2026:** option (a), complete data and the strict rule; weekend special sessions are not required.

## Strategy research (29 Nov 2026)
See `STRATEGY_CANDIDATES.md`. No source found shows that any listed intraday rule makes money on NSE stocks after costs. The best lead is the opening range breakout with a volume filter. **The saved 15-minute data is too coarse to test its tight stop**, so finer data is needed first.

## Condition-based rules (approved 29 Nov 2026)
The design now uses condition rules: if all conditions are met, use that rule's entry, stop and exit; otherwise no trade (`ARCHITECTURE.md`, section 7). Matching was built later the same day.

## Data options (checked 29 Nov 2026)
`STAGE_1_FINDINGS.md`, section 4b. Upstox publishes free 1-minute history from January 2022 and allows saving and backtesting it for private use. Splits, delisted stocks and completeness are unconfirmed. **Proposed next:** a small sample (5 stocks, 3 months) checked against the NSE daily files before any full download. Needs the owner's Upstox account and approval.

## Sample downloader (built 29 Nov 2026, never run against Upstox)
`tools/download_sample.py` fetches 1-minute candles for 5 stocks, 1 Sep to 27 Nov 2026 (15 requests), saves the replies unchanged, checks them against the NSE daily files and writes `SAMPLE_DATA_REPORT.md`. Tested with made-up replies only. Settings: `config/sample_download.toml`. **Waiting for the owner** to check Upstox's terms, create the read-only Analytics Token and run `--download` in their own PowerShell window.

## Kotak history (29 Nov 2026)
The owner chose to look at Kotak. Its Trade API Disclaimer restricts building databases or permanent copies unless permitted (`STAGE_1_FINDINGS.md`, section 4c). **No Kotak downloader is written.** Waiting for Kotak's written answer, or the owner's choice to use the Upstox sample downloader, which is built.

## First strategy test (29 Nov 2026)
The owner chose **Upstox** and asked to test the **opening range breakout first**. Built: decision code, charges, minute-by-minute engine and pass marks, tested with made-up data. **No real result exists.** In a worked example, charges plus assumed slippage are about 0.8 times the price loss at the stop. Later the same day the owner said they have only a Kotak account (next sections).

## Earlier Kotak download (checked 29 Nov 2026)
The old project has a Kotak 15-minute history downloader (`nse_agent/kotak_history.py`), and its documents call the `deep` set a Kotak archive. In our copy of that set, 201 of 203 files start in July 2022. The files do not record their source, and the old project also used Yahoo. So 15-minute history from Kotak appears to reach July 2022; **1-minute depth is still unknown**. The earlier download does not settle the question in Kotak's terms.

## Kotak sample downloader (built 29 Nov 2026, never run against Kotak)
The owner has only a Kotak account and asked for this. It replaces the Upstox sample as the next step; the Upstox tool is kept. `tools/download_kotak_sample.py` fetches the same 5 stocks and dates in 1-minute candles, then checks 30 days at five older dates to see how far back the history goes. It does not use Kotak's software package and has no login or order code. Tested with made-up replies only. **The question in Kotak's terms is still open** (`STAGE_1_FINDINGS.md`, section 4c); asking Kotak first is recommended.

## Kotak sample result (29 Nov 2026)
The owner ran the download; it completed (`SAMPLE_DATA_REPORT.md`, reviewed in `SAMPLE_DATA_REVIEW.md`). 1-minute data came back for RELIANCE at all five dates tried, from January 2022. To handle before a full download: the 9:15 candle rule, and an unexplained candle count in January 2022. The question in Kotak's data terms is still open.

## Full test pieces (built 29 Nov 2026)
The owner approved the test plan with 9:15 rule A. Built: resumable full download, January 2022 check, loading, approval block, record of runs, locked final period and result page. Tested with made-up data; the 9:15 rule was also checked on the real sample. **No full download and no strategy result yet.**

The added data-handling rules were also approved on 29 Nov 2026.

## Decision path and stage 6 core (built 29 Nov 2026, made-up data only)
Built: rule cards, matching, confidence gate, trade size with charges, money limits, suggestions with a decision record, exit rules and some warnings, pretend broker, order handling and broker comparison. The market reading now follows the approved design: only events, stress, halt and an early (pre-open) view block every rule; other unknown facts block only the rules that need them.

**It still gives no real suggestion.** Blocking it: no approved rule; confidence numbers not decided; the limit per stock is not set; charges are confirmed (1 Dec 2026) but not yet passed to the live sizing code; no live data; nothing gathers stock facts (price, price step, sector, liquidity) or the day's money figures.

**Not built in stage 6:** trailing stops and strategy warning signs; flickering, sudden-move and big-player warnings; the retry after a missed entry; the check that charges are not too large for the expected gain; futures or options sizing. The pretend order handling does not itself repeat the money-limit check before sending; add that before any automatic phase. Stage 6 is done only when the owner agrees.

## Waiting for the owner (list of 29 November; several items are overtaken, see "Latest" at the top)
1. Decide the one-minute time-shift rule (`SAMPLE_DATA_REVIEW.md`). No test is run before that.
2. Send the Kotak questions (`STAGE_1_FINDINGS.md`, section 4c) before the full download.
3. Then `Download Kotak History.bat` (about 6 hours, can be stopped and run again). Files are saved unchanged, so the time-shift decision does not affect the download.
4. Replace the consumer key that was posted in chat, if not already done.
5. Charges: brokerage and equity taxes confirmed 1 Dec 2026. Still open: F&O taxes and fees, and the DP charge per sale.
6. Write your other strategy ideas when ready.
7. Review the proposed numbers in `config/data_checks.toml` and `config/market_conditions.toml`.

## How the documents are organised
| Document | Answers |
|---|---|
| `PROJECT_STATUS.md` | Where are we, and what is next? |
| `ARCHITECTURE.md` | How should the whole tool work? |
| `FILE_GUIDE.md` | What is each file for? |
| `HOW_TO_MAKE_CHANGES.md` | Where do I change something? |
| `DATA_QUALITY_REPORT.md` | How good is the saved data? |
| `MARKET_CONDITION_HISTORY.md` | How do the market rules describe past days? |
| `STAGE_1_FINDINGS.md` | What could block the build? |
| `STRATEGY_CANDIDATES.md` | Which ideas are waiting for testing? |
| `SAMPLE_DATA_REVIEW.md` | What did the downloaded sample show? |
| `ORB_TEST_PLAN.md` | How will the first strategy be tested, and what counts as a pass? |
| `../data/DATA_CATALOG.md` | What data do we have, and where did it come from? |

## Rules for keeping it organised
- One job per file; the file name says the job.
- Every code file starts with what it does, why, when to change it, its stage and its true status.
- Settings live in `config/`, never hidden in code.
- No passwords, keys or tokens anywhere in the project. One exception, asked for by the owner: the dashboard password in `.env`, which Git is told to ignore.
- After any change: `python -I tools/make_file_guide.py`, then `python -m pytest -q`.
- Update this page when a stage changes.
