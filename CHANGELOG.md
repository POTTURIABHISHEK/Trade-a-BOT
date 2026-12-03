# Changelog

What changed, newest first. From the first commit on, git keeps every change: use `git log` to see them and
`git diff <commit>` to see exactly what a change did. Before that commit no earlier versions were saved, so the
baseline below lists by file date (not by line) what is new on 2 Dec 2026 and what is older.

## Rule for every change from now on

- One change = one commit, with a message that says what changed and why (the plan or result doc it follows).
- Paper-trading code (`tools/live_paper_day.py`, `tools/situation_check.py`, `tools/paper_portfolio.py`, the cards
  in `src/abhi_trader/strategies/approved/`) changes only with the owner's OK, and the full test suite must pass.
- Research tools write a plan in `docs/CLIMATE_TEST_PLAN.md` BEFORE the run, and a result doc after.
- Never committed: `data/` (Kotak data is for personal use only), `.env` (dashboard password), any key.

## 3 Dec 2026: Gemini replaces OpenAI; news veto on paper entries, authorised sources only

- Owner: use only Gemini (`gemini-3.5-flash-lite`, key `GEMINI_API_KEY` in `.env`), remove OpenAI from the code, use
  it for news and for decisions, from authorised data only, and only when there is high impact.
- New `src/abhi_trader/ai/gemini_gateway.py` (Google Search, 20 s limit, 50 requests a day, key only in the header),
  `config/authorised_sources.toml` (official: NSE, BSE, SEBI, RBI, MCA, PIB, gov.in, depositories, IPO registrars;
  press: ET, Mint, Business Standard, BusinessLine, NDTV Profit, Reuters), `news/check_authenticity.py`,
  `news/news_triggers.py` (free high-impact trigger), `news/analyse_news.py` and `ai/answer_formats.py`.
- Veto only (owner's choice): an authentic, high-impact event against a new entry blocks it. F&O paper trades at 15:05
  (`tools/paper_portfolio.py`, `tools/live_paper_day.py`) and long-term buys (`long_term/paper_long_term.py`: the next
  candidate is bought instead). No trigger, or Gemini down: nothing blocked. Rules in `docs/NEWS_PLAN.md`.
- Live IPO drafts (`ipo_analysis/live_ipos.py`) now use Gemini; a score whose source is not an authorised site that
  Google really read counts as not scored. Screens say "Gemini draft". `openai_gateway.py` removed.

## 2 Dec 2026: every segment tested as deployed; business rules enforced

- F&O paper portfolio now enforces the business rules on every trade, whatever a card says: 1 lot (65), most a
  trade can lose Rs 31,500, no new trade once the month has lost 20% (Rs 30,000). Before, only capital and live
  prices were checked.
- The Stop switch (dashboard / tools/stop_switch.py) now stops new paper trades: F&O entries and long-term buys.
  Before, it was shown on the dashboard but nothing in paper trading read it.
- Long term: a run stopped between writing the trades and saving the state no longer books the same trades again
  (rows are written once).
- Preflight shows the four segments in one format (intraday watch only, F&O paper, long term paper / waiting,
  short term not traded), the Stop switch and this month's result against the limit.
- Tests: business rules, Stop switch, a 10-day soak of the live day (every rule checked after each day), long-term
  Stop and crash re-run.

## 2 Dec 2026: ready to deploy for paper trading

- Dashboard in Docker: "Docker Dashboard.bat" runs it at http://127.0.0.1:8891/ (published on this PC only; `.env`
  and `data/` mounted read-only). `web_app.Dashboard` takes an optional bind address and public port for this; the
  default is unchanged (this PC only).
- Screens corrected: F&O said "Nothing was judged safe to trade" and the Strategy agent "no approved rule". Now:
  23 NIFTY option cards approved for PAPER trading (round W1), none for real money. Intraday (shares) still has no
  approved strategy, which is true.

- A restarted or second window never takes a trade twice: if today's 15:05 decision is saved, it is not repeated.
  A window started after 15:15 takes no trade that day (the system was tested deciding at 15:05); the close is still
  marked and the prices saved. Only one Live Paper Day window can run at a time (a lock Windows frees on close).
- Every message of the day is written to `data/live_day_check/logs/live_paper_day_<day>.log`; an unexpected error
  is logged with its details instead of closing the window.
- New `tools/paper_preflight.py` ("Paper Trading Preflight.bat"; also run by "Live Paper Day.bat" first, which
  does not start on a STOP): Python and libraries, the 23 cards, holiday list, days to type, price estimate ready,
  disk, PC sleep, no second window, paper code committed, paper account, and with --tests the paper tests.
- "Install Morning Start.bat" / "Remove Morning Start.bat": optional Windows task opening the day at 09:20 Mon-Fri.
- `docs/PAPER_TRADING_RUNBOOK.md`: setup, the day hour by hour, what to do when something goes wrong.
- `pyproject.toml`: `[paper]` extra (pandas, numpy) for the live day.
- Tests: `tests/unit/test_paper_deploy.py`.
- Docker check before pushing: `Dockerfile`, `.dockerignore`, `docker/container_check.py`, "Docker Check.bat".
  A clean Linux box builds and tests the screens, then runs every Python test, the paper preflight (data/ mounted
  READ-ONLY) and a dashboard server check (start, screens, wrong / right password, a logged-in request), and says
  why a step failed. The key, `.env` and `data/` are never copied into the image.
- Found by it and fixed: without `data/options_end_of_day/index_options_daily.csv` (a new PC) the option price
  estimate crashed the live day at 15:05. It now uses the saved ratios, or plain VIX pricing; an estimate is only
  shown, never traded.

## 2 Dec 2026: dashboard test fixes; opening range breakout re-approved as orb-in-2

- Owner re-approved the opening range breakout rules as `orb-in-2` (same rules with the flat Rs 10 brokerage confirmed
  1 Dec). orb-in-1 stays in the test record: it failed the first period (1,889 trades, -Rs 99,209).
- A dashboard left running after the code changed is now named: the screens show "OLD VERSION RUNNING", and Open
  Dashboard says an old copy holds the port. (The 29 Nov copy was still running and answered the new screens wrongly.)
- History shows the real first-period result of every rules version, from the test record, instead of a sample line
  that said "Not tested yet" while System said "Failed". System names the current version.
- The 3D background no longer draws in slow software mode (it froze a tab), starts after the words are shown, and
  stops moving by itself when pictures come out slowly. Same rule for the 3D agents scene.
- New IPOs: an unrated IPO shows "AVOID until scored" (missing data, not a weak IPO); subtitle and section notes match
  what the screen does. System shows "2 days 20 hours ago" instead of minutes. An empty password gets a hint and is not
  counted as a wrong try.

## 2 Dec 2026: every strategy traced against the backtest; holiday-aware trading days

- All 23 spread cards checked rule by rule against the backtest situations (tools/situation_frequency.py): same
  conditions, strikes, wings, expiries, expiry-day rules and leftover order. Naked puts and the watch card are not
  in the system, as tested.
- 1,210 days (2022 - Nov 2026) replayed through the live fact code against the backtest facts: move, range, up
  streak, 50 / 200-day trend, previous VIX, VIX 5-day change, yesterday's move, weekday, monthly-expiry week and
  breadth match. Gap found and fixed: trading days to expiry ignored market holidays (93 days differed, 74 changed
  the "3 days before expiry" situation); now holidays from `config/market_holidays.toml` (owner types NSE's list once
  a year) and those found live are skipped: 4 days left, all special-session or end-of-data cases.
- Known and accepted: the live tool does not run on weekend special sessions (1 Feb 2025 Budget day in 5 years).

## 2 Dec 2026: paper trades behave like real trades; no stoppers in the live day

- A trade is taken only with a LIVE bid (sold leg) and ask (bought leg) with at least one lot (65) on offer at that
  price; an estimated price or a thin quote is skipped with the reason ("a real order could not be placed").
- Order ticket for each trade, hedge first: 1. BUY the protective option at the ask, 2. SELL at the bid; net credit
  after charges and the most it can lose.
- At 15:31 every open spread is marked at its real cost to close (buy back at the ask, sell the hedge at the bid,
  plus charges): `data/live_day_check/portfolio_mark_to_market.csv`.
- Account view (live window, option 9): capital, realised and unrealised result, equity, margin used and free.
- No more stoppers: a market holiday is found from Kotak's previous close and recorded
  (`data/live_day_check/market_holidays.csv`); a missed trading day is typed in the live window (the last one's close
  and VIX offered from Kotak) instead of stopping the day. Every gap check skips recorded holidays.
- The live window now says to stay open until about 15:47 (prices are saved at 15:46), not 15:32.
- Tests: `tests/unit/test_live_paper_trade.py` (a paper trade end to end, thin quote, holiday, missed day).

## 2 Dec 2026: baseline commit (paper trading of the round-W1 system starts)

### NEW today: the options system that is now paper traded

- `tools/paper_portfolio.py` (+ `tests/unit/test_paper_portfolio.py`): the round-W1 system. From the situation
  entries saved at 15:05 it takes each distinct spread once, in the tested order D, F, A, E, B, I, G, H, C, while
  the capital of all open spreads stays within Rs 1.5 lakh (portfolio capital: put and call spreads on one expiry
  offset). Book: `data/live_day_check/portfolio_paper.csv`; shown by option 9 and at the end of a live day.
- Card A: the 8 cards `nifty_*_put_spread_3pct_500` were RENAMED `nifty_*_put_spread_3pct_400`, wing 500 -> 400
  (`docs/WORST_MONTH_STUDY.md`, fix F4).
- 8 new cards (ranks 18-25): leftover and expiry-day situations (`docs/CLIMATE_TEST_RESULT.md` rounds 25-30).
- `tools/situation_check.py`: leftover situations, third expiry, yesterday's move, iron condor pairs; NEW refusal of
  any spread whose credit after charges is zero or less (the old 500-point loss cap had hidden this).
- `tools/live_paper_day.py`: third expiry; runs the paper portfolio after the situation check.
- `tools/option_price_estimate.py`: the learned ratios are saved in `data/options_end_of_day/estimate_ratios.json`
  (learning took about 4 minutes at 15:05; now seconds).
- `tools/measured_spreads.py`: real slippage from live quotes (valid after 200+ quotes on 10+ days).

### NEW today: research behind it (results only, nothing live)

- Coverage: `tools/situation_search7.py`, `tools/situation_frequency.py`, `tools/which_rule_blocks.py`.
- ROI: `tools/situation_roi.py`, `tools/roi_loop.py` (R1-R7), `tools/roi_root_cause.py`, `tools/sigma_spreads.py`
  (S1-S2), `tools/intraday_exit_test.py` (X1), `tools/roi_loop_l1.py` (L1-L2), `tools/roi_loop_l3.py` (L3).
- Worst months: `tools/worst_month_study.py`, `tools/worst_month_fix.py` (W1).
- Docs: `docs/SITUATION_ROI.md`, `docs/ROI_ROOT_CAUSE.md`, `docs/ROI_LOOP_RESULT.md`, `docs/SIGMA_SPREADS_RESULT.md`,
  `docs/INTRADAY_EXIT_RESULT.md`, `docs/WORST_MONTH_STUDY.md`; plans appended to `docs/CLIMATE_TEST_PLAN.md`.
- Tests: `tests/unit/test_roi_capital.py`, `tests/unit/test_measured_spreads.py`.
- `pyproject.toml`: research libraries pinned (`[research]`).

### Also changed on 2 Dec 2026 (other work: long-term, IPO, dashboard)

- `long_term/` (factors, backtest, paper long-term, target loop) and `docs/LONG_TERM_*.md`.
- `ipo_analysis/` (live IPOs, scorecard) and `docs/IPO_ANALYSIS_PLAN.md`.
- Dashboard: `src/abhi_trader/dashboard/web_app.py`, `frontend/src/` (IPO and long-term pages).
- `tools/download_nse_daily.py`, `research_short/corporate_actions.py`, several `.bat` launchers.

### OLDER (28 Nov - 1 Dec 2026 and before)

Everything else: the day-type research (`research_day_types/`), losses and short research, the F&O daily tests
(`research_fno/`), the old backtester (`backtesting/`), the in-day check, the Kotak and NSE sources (`src/`), the
first situation rounds (`tools/situation_search6.py` rounds 6-27) and the 17 earlier option cards.
See `docs/FILE_GUIDE.md` for what every file does.
