# Abhi-AI-Trader — Easy Beginner's Guide & Where the Gaps Are

> [!IMPORTANT]
> **The Honest 10-Second Summary**
>
> Imagine building an armored delivery truck before choosing which goods make money to carry. Right now:
> - **What works:** The locks, tamper-proof diary, data inspector, market-weather reader, safe trade-size calculator, practice simulator, historical test tracks, and local password-protected dashboard are **built and tested** (`566 passed` automated checks in Python).
> - **What does NOT work yet:** **Nothing trades real money, and nothing gives real trade suggestions.** Every strategy tested so far lost money or failed safety marks after real taxes and slippage. There is **no live price feed, no broker order wire, no news/AI connection**, and most screens in the browser dashboard still show **pretend sample cards**.

---

## 1. The Whole Office in One Picture

Every piece of this project works like rooms in a super-strict trading office. Each room checks the work of the room before it. If anything looks wrong, missing, late, or risky, that room **hits the brakes** and refuses to allow new trades — while still letting you close or protect open ones.

```mermaid
flowchart LR
    P0["Phase 0: Locks, Rules and Diary - BUILT"] --> P1["Phase 1: Download Prices - PARTLY BUILT"]
    P1 --> P2["Phase 2: Quality Check and Cleaning - BUILT"]
    P2 --> P3["Phase 3: Market Weather Reader - PARTLY BUILT"]
    P3 --> P4["Phase 4: Rule Match and Safe Size - BLOCKED BY GAPS"]
    P4 --> P5["Phase 5: Orders and Trade Guard - PAPER ONLY"]
    P2 -.-> P6["Phase 6: Backtest Labs and IPO Tool - PARTLY BUILT"]
    P0 -.-> P7["Phase 7: Web Dashboard and Empty Rooms - PARTLY BUILT"]
    P5 -.-> P7
```

---

## 2. Spotlight: Every Gap Found in This Project

Before diving into each phase, here is the complete list of **every gap, missing bridge, unfinished safeguard, and real-world blocker** currently stopping this project from running live or passing tests.

### A. Gaps Stopping Any Live Suggestions Today ("Why Output Is Always Zero")
1. **Zero Winning Strategies Approved:**
   - Every intraday stock strategy tested so far failed to beat real brokerage, taxes, and slippage targets (`0 of 105` old versions passed, `0 of 48` refinements passed, ORB lost money, and `0 of 28` loss patches passed).
   - In F&O daily tests, only `1 of 54` (`NIFTY V2`) hit profit marks — and was **rejected as too dangerous** because uncovered option selling can lose unlimited money and needed Rs 1.24 lakh (more than your Rs 60,000 capital). All `16` F&O refinements failed.
   - As a result, the approved-strategies folder is **empty**, and confidence levels are **empty**, which tells the engine every idea is "unproven" and gives it **Rs 0** allowed risk.
2. **Per-Stock Spending Cap Left Blank:** In [risk_limits.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/risk_limits.toml), the maximum rupee cap for any single stock is commented out (blank). Even if an approved strategy existed, the decision maker refuses to run until this number is filled in.
3. **Missing "Daily Fact Collector" (`PROJECT_STATUS.md`):** Nothing automatically gathers a stock's live price, minimum price step, sector name, or liquidity — nor fetches today's starting cash — to feed into the decision maker.

### B. Gaps Inside the Safety & Order Engine
4. **Order Sender Trusts the Suggestion Step Without Re-Checking Money Limits:** As noted in [PROJECT_STATUS.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/PROJECT_STATUS.md), the simulated order sender does not re-verify daily/open-trade money caps itself before sending an order. Safe while suggestions are manual, but a gap that must be closed before any future automation.
5. **Several Planned Safeguards Not Built Yet:**
   - No **trailing stops** yet (to lock in profits as price moves in your favor).
   - No **retry after a missed entry** (even though [trading_rules.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/trading_rules.toml) writes down `1` retry).
   - No check that **expected profit is big enough compared to taxes/charges**.
   - No **live price warnings** for flickering prices, sudden unexplained spikes, or giant institutional moves.
   - No **position sizing formula for F&O** (Futures & Options) contracts yet.

### C. Data Gaps Breaking Market Weather & Research Tests
6. **No Official NSE Holiday List & No Split/Bonus File (`data/corporate_actions/` is empty):**
   - Without a split/bonus table, a normal 1-for-2 stock split looks like a sudden `-50%` price crash (`2,263` huge unverified drops found in [DATA_QUALITY_REPORT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/DATA_QUALITY_REPORT.md)), and **older saved Kotak minute prices appear altered for later splits** (`GAP_SEGMENTS.md`).
   - Because of missing corporate-action records AND unconfirmed broker delivery fees in [swing_test.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/swing_test.toml), the **Short-Term Swing test lab has never been run on real data**.
   - Across saved history, **zero per-stock price files passed every check cleanly** (broken rows, missing days, negative volumes in old 15-minute sets, and dead quotes on 10, 23, and 24 Nov 2026).
7. **Strict Market Weather Still Missing 4 NIFTY & 18 VIX Weekdays (`MARKET_CONDITION_HISTORY.md` & `PROJECT_STATUS.md`):**
   - On 1 Dec 2026, skipping the `10` weekend special sessions cut missing-day direction blocks down from `25.1%` to **`7.3%`** (`2026-11-27` direction now reads **`bullish`**!).
   - However, saved files still miss **4 NIFTY weekdays** (`2018-01-01` through `2019-03-29`) and **18 India VIX weekdays** (including `2026-01-01`), leaving volatility **`unknown` on `83.3%` of days** (estimate once filled: ~`10%`). [fill_index_gaps.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/fill_index_gaps.py) + `Fill Index Gaps.bat` were built for this, waiting for you to download NSE historical CSVs by hand and apply them.
   - **Also missing for Bullish vs Bearish:** No GIFT Nifty, global cues, crude oil, USD/INR, FII/DII flows, option-chain OI/PCR, or live sector/breadth feeds exist yet!
8. **Inside-the-Minute Blind Spot & Unmeasured Slippage:**
   - 1-minute files don't record whether High or Low happened first inside a minute (leaving `714` ORB breakouts hit conservatively by stops in the same minute).
   - Slippage (the extra cost between quoted price and real fill) is only guessed (`0.05%` / `0.10%`) — never measured from real trades.
9. **No Free Verified Option Minute Data (`PLATFORM_GAPS.md`):** Expired option minute prices are blocked until either Kotak's free check is run during market hours (`Check Kotak FnO Data.bat`) or a paid data plan is approved.

### D. Unbuilt Live Connections, Legal Questions & Owner Decisions
10. **19 Empty Python Placeholder Files ("Rooms Waiting to Be Furnished"):**
    - Live Kotak prices, news feeds, exchange filings, global markets, real Kotak orders, AI (Gemini; was OpenAI until 3 Dec 2026), all 4 news modules, all 3 email/urgent alert reports, performance review report, research helper, daily scheduler (`schedule`, `trading_day`), outside health monitor — plus cloud deployment (`deploy/`) — are all **unbuilt empty stubs**.
11. **News & Company Announcements Have No Legal Source (`PLATFORM_GAPS.md`):** Automated collection from NSE appears banned by NSE terms; BSE bulk feed pricing/terms are unknown; RBI/SEBI RSS reuse rules aren't confirmed yet.
12. **Kotak Legal, Account & Cost Questions Open (`STAGE_1_FINDINGS.md`):**
    - Kotak customer care gave only a **verbal** "personal use only" reply on saving price history — their written disclaimer forbids building permanent databases without permission.
    - Real-money auto orders face Nov 2026 NSE/BSE restrictions limiting static-IP access to approved "tech-savvy investors" — Kotak hasn't confirmed your eligibility.
    - Kotak does **not** support bracket/cover orders, and your **actual brokerage charges** aren't confirmed yet (modelled charges eat roughly half of all trading costs in past tests!).
    - Weekly and monthly loss limits aren't decided yet, and `PROJECT_STATUS.md` reminds you to rotate any Kotak consumer key previously pasted in chat.

### E. Dashboard & Testing Blind Spots
13. **Dashboard Displays Fake Sample Screens Alongside Two Real Widgets:**
    - **Today, Open Trades, Safety Limits, History, and the 5 Market Section screens** show hardcoded sample numbers (`Today`, `Open Trades`, `History`, `SectionPage`). That is why **System Status** correctly says ORB *"Failed the first period"*, while **History** still shows *"Not tested yet"*!
    - Dashboard security gaps noted in `PROJECT_STATUS.md`: no phone-app 2FA login, no HTTPS encryption (safe right now only because locked strictly to your own PC), and **no "Close All Open Trades" panic button** on the Stop screen.
14. **Parts Tested Only With Pretend Data or Limited Windows:**
    - The anti-cheat "future data checker" (`future_data_check.py`) was only run on **39 days of 149 old intraday rules** — not yet proven on all years or on the Swing/F&O test engines.
    - `Check Older Kotak History.bat`, `Check Kotak FnO Data.bat`, and the IPO prospectus tool (`ipo_analysis/`) were only tested with made-up test files — never run against real broker/IPO files yet.
    - The database and dashboard are tested only on **Windows + local SQLite** (not Linux or PostgreSQL cloud hosting).
    - The proposed bullish-day-type test plan (`DAY_TYPE_TEST_PLAN.md`) waits for owner approval (`32` bearish days across `2022–2024` are too few to test reliably).

---

## 3. Phase-by-Phase Walkthrough (Simple Analogies & Examples)

Let's follow what happens step-by-step on a single pretend trading day starting at **Rs 60,000**, using everyday English so you know **where every file lives** and **where to look if an output looks wrong**.

---

### Phase 0 — Waking Up Safely, Checking Locks & Reading the Rules
**Status:** Built & Working on Windows (`2` future scheduler files unbuilt)

**Everyday Analogy:** Before opening a shop in the morning, the manager makes sure no duplicate keyholder is already inside, unlocks the rulebook, checks whether the big red **Emergency Stop** switch on the wall is flipped on, and inspects every page of the paper ledger to verify nobody erased or altered yesterday's ink.

#### How It Works (Step-by-Step Example)
Suppose your laptop lost power yesterday afternoon while placing an order, and you start the program at **10:02 AM today**:
1. **One Copy Only:** It places a digital door-lock so you cannot accidentally open two trading engines at once.
2. **Strict Rulebook Check:** It reads your 6 rule files in `config/`. Even if someone tries to edit a config file to allow real money, margin borrowing, or risking Rs 1 on an "unproven" idea, the program **refuses to start** because those safety promises are welded shut in code (`paper` mode only, `suggestions_only`, zero margin).
3. **Emergency Switch Check:** It looks for the `STOP` file. If that switch is on — **or if the runtime folder itself cannot be read** — the system refuses all new buy/sell entries, while still allowing three emergency actions: cancelling pending entries, placing missing stop-losses, and closing open trades. Turning `STOP` back off requires typing `"RESUME"` plus a written reason.
4. **Tamper-Proof Diary & Cash Math:** Every event in the diary is linked with a digital wax seal to the line before it. If yesterday's power cut left an order hanging mid-send, startup automatically marks it **"unknown — must check with broker"** and blocks new trades until resolved. Then it counts your true cash:
   - Starting money: **Rs 60,000**
   - Yesterday closed profit **+Rs 200** minus **Rs 20** fees = **+Rs 180** net
   - Currently holding a Rs 10,000 **short** trade = uses **Rs 10,000** full cash (because borrowing leverage is forbidden!)
   - Remaining cash available for new ideas = **Rs 50,180**.

#### Where Wrong Outputs Come From in Phase 0
- **"Program won't start / already running"** -> Look at [single_instance.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/single_instance.py) (another window is open holding the lock).
- **"Program blocked because STOP is on"** (even when you didn't hit Stop) -> Look at [stop_control.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/stop_control.py) (if the `runtime` folder is missing or unreadable, it flips into Stop mode safely).
- **"Config error on startup"** -> Check typos or blank/invalid numbers across the 6 config files via [settings.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/shared/settings.py).
- **"Diary corrupted"** -> Look at [journal.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/portfolio/journal.py) and [safe_start.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/safe_start.py) (someone edited or deleted rows directly in the database).

#### All Files in Phase 0
- **Rule Files (`config/`):** [risk_limits.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/risk_limits.toml) (Rs 60,000 capital, Rs 300/150/0 risk by confidence, Rs 900 daily stop, max 3 trades/day, pause after 2 losses, Rs 6,000 drawdown review, max 2 open, 1 per sector, per-stock limit blank!), [trading_times.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/trading_times.toml) (`08:30` report, `14:45` last entry, `15:10` close intraday, 5-min chart), [trading_rules.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/trading_rules.toml) (`1` retry, no same-day re-entry after stop, warn at 50% loss, news exit needs price confirmation, NIFTY 200), [ai_settings.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/ai_settings.toml) (Gemini, gemini-3.5-flash-lite, 20s timeout, 20/50 daily call limits).
- **Core Infrastructure (`shared/`, `orchestrator/`, `portfolio/`, `tools/`):** [pyproject.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/pyproject.toml) (Python setup), [settings.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/shared/settings.py) (safety-locked rule loader), [clock.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/shared/clock.py) (strict India timekeeper), [money.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/shared/money.py) (exact rupee & paise rounding), [database.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/shared/database.py) (durable diary storage), [message_formats.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/shared/message_formats.py) (standard OK/Degraded/Failed report cards), [single_instance.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/single_instance.py) (one-copy lock), [stop_control.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/stop_control.py) (Emergency Stop file), [safe_start.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/safe_start.py) (crash recovery & startup check), [journal.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/portfolio/journal.py) (tamper-proof diary), [positions.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/portfolio/positions.py) (live share & cash counter), [stop_switch.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/stop_switch.py) (terminal Stop switch tool), [dry_run.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/dry_run.py) (offline mock-day check).
- **Empty Placeholders:** [schedule.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/schedule.py), [trading_day.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/trading_day.py).

---

### Phase 1 — Gathering Historical & Sample Market Prices
**Status:** Historical Downloaders Built; **Live Feeds & News Connectors Unbuilt** (`4` empty stubs + legal terms open)

**Everyday Analogy:** Sending a courier to pick up price books from Kotak or Upstox. The courier is blindfolded so they can ONLY visit exact approved bank addresses, never hand your password to a random website, and match stocks using permanent ID numbers (like an Aadhaar/passport number) in case a company changed its name!

#### How It Works (Step-by-Step Example)
When you run [Download Kotak Sample.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Download%20Kotak%20Sample.bat) (configured by [sample_download.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/sample_download.toml) for `2026-09-01` to `2026-11-27` on `RELIANCE`, `HDFCBANK`, `INFY`, `CONCORDBIO`, `JSWDULUX`):
1. Reads your private API key safely from `.env` (never prints or saves it into logs).
2. Downloads NSE's public stock directory **without** attaching your secret key, then finds each stock by its `-EQ` equity name and permanent ISIN code (if a stock renamed itself later, the permanent ISIN still finds it).
3. Asks Kotak in **30-day chunks** (up to 20 MB per reply, blocking redirects, and immediately rejecting any reply that accidentally echoes your secret key back!).
4. Saves raw files unchanged and records progress after every piece so big NIFTY 200 downloads (`Download Kotak History.bat`) can be stopped and resumed anytime.

#### Gaps & Where Wrong Outputs Come From in Phase 1
- **Gap:** Live prices, news feeds, exchange filings, and global market connectors are empty stubs — **nothing fetches live prices during trading hours today**.
- **Gap:** Kotak only verbally said personal backtesting is okay (no written email on file), and older saved minute prices appear adjusted for later splits without a split table.
- **"No 5-minute files found"** -> Check [DATA_CATALOG.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/data/DATA_CATALOG.md): the copied local archive (`6,637 files / 2,136 MB`) has **zero** ready-made 5-minute files; the system builds 5-minute bars from 1-minute files instead!
- **"Website rejected or key error"** -> Check [kotak_history.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/kotak_history.py) or [upstox_history.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/upstox_history.py) (you included `"Bearer "` in Kotak's key, or the website redirected).

#### All Files in Phase 1
- [sample_download.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/sample_download.toml), [DATA_CATALOG.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/data/DATA_CATALOG.md), [market_history.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/market_history.py) (standard candle file reader/writer), [kotak_history.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/kotak_history.py), [upstox_history.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/upstox_history.py).
- **Tools & `.bat` Shortcuts:** [copy_old_data.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/copy_old_data.py), [check_all_data.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/check_all_data.py), [describe_saved_days.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/describe_saved_days.py), [download_sample.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/download_sample.py), [download_kotak_sample.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/download_kotak_sample.py) + [Download Kotak Sample.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Download%20Kotak%20Sample.bat), [download_kotak_history.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/download_kotak_history.py) + [Download Kotak History.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Download%20Kotak%20History.bat), [check_kotak_older_history.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/check_kotak_older_history.py) + [Check Older Kotak History.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Check%20Older%20Kotak%20History.bat).
- **Empty Placeholders:** [kotak_prices.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/kotak_prices.py), [news_feeds.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/news_feeds.py), [exchange_filings.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/exchange_filings.py), [global_markets.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/sources/global_markets.py).

---

### Phase 2 — Data Inspector & Cleaning Morning Clock Glitches
**Status:** Built & Tested (Thresholds in config are **proposed**, not final owner-approved!)

**Everyday Analogy:** A strict food inspector checking every fruit crate before the chef cooks. Rotten fruit goes straight in the trash (`FAIL`), bruised fruit sets off an alarm banning new dishes (`DOUBT`), and tiny cosmetic spots earn a harmless sticker (`NOTE`). Meanwhile, a careful cleaner fixes two known vendor clock mistakes without ever inventing fake prices.

#### How It Works (Simple Examples)
1. **Live Quote Check Example:** Suppose a stock shows Buy price **Rs 100.00**, Sell price **Rs 100.70**, updated 2 seconds ago:
   - Age is `2` seconds (under the `5`-second freshness limit — good).
   - Gap between buy and sell is **Rs 0.70 on Rs 100 (`0.70%`)** — wider than the **`0.5%`** allowed limit in [data_checks.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/data_checks.toml).
   - The inspector stamps this quote **`DOUBT`** -> Phase 4 refuses new entries so you don't pay a wide illiquid spread!
2. **The Two Approved 1-Minute Cleaners ([clean_minute_day.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/data_quality/clean_minute_day.py)):**
   - **15:30 Late-Clock Fix:** Indian markets finish their last regular minute at `15:29`. Some January 2022 files stamped every bar 1 minute late (`09:16` to `15:30`). Whenever **half or more** of stocks on a date have a `15:30` candle (found on 15 days in Jan 2022), the cleaner shifts that entire day back by **1 minute**.
   - **09:15 Opening-Bell Glitch Fix ("Rule A"):** Occasionally the `09:15` opening candle reports an open/close outside its low-to-high wick. At `09:15` only, Rule A gently stretches the high/low wick just enough to cover open and close without faking volume or direction. If that impossible price happens at any later minute (`11:20`), the whole file fails inspection! If two *different* candles claim the exact same minute, that stock-day is thrown away completely.

#### Gaps & Where Wrong Outputs Come From in Phase 2
- **Gap:** Quality limits in [data_checks.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/data_checks.toml) are marked **proposed**, and there is **no official holiday list** — so valid market holidays look identical to missing data!
- **"All my saved historical stocks showed problems in the report"** -> See [DATA_QUALITY_REPORT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/DATA_QUALITY_REPORT.md): checking whole multi-year histories flags even a single 2018 glitch or missing special weekend session (even though live checks only inspect the recent window they actually use).
- **"Why did candles shift by 1 minute?"** -> Check [clean_minute_day.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/data_quality/clean_minute_day.py) (`>= 50%` stocks showing `15:30` triggers the full-day `-1 min` shift).

#### All Files in Phase 2
- [data_checks.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/data_checks.toml) (minimum `60` candles, `90s` intraday lateness allowance, `20%` daily / `10%` intraday jump alarm, `5s` max quote age, `0.5%` max buy-sell spread, `1.0%` max two-source mismatch), [check_data.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/data_quality/check_data.py) (`PASS` / `NOTE` / `DOUBT` / `FAIL` grader), [check_minute_sample.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/data_quality/check_minute_sample.py) (1-min audit report builder), [clean_minute_day.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/data_quality/clean_minute_day.py) (safe Jan-2022 / `09:15` cleaner).

---

### Phase 3 — Measuring Stock Math & Reading Today's Market Weather
**Status:** Built for Indicators & 2 Daily Factors; **Gaps Block Saved History**

**Everyday Analogy:** A strict weather forecaster who refuses to look out the window at a half-formed storm cloud (`10:03 AM` stays blind to the `10:00–10:05` candle until `10:05` finishes!) and grades 7 separate weather signs so you never mistake a wild crash for a quiet trending day.

#### How It Works (Simple Examples)
1. **No Future Peeking (`calculate_indicators`):** At `14:00`, daily averages only use days finished up to yesterday (today doesn't exist until `15:30` close). At `10:15`, relative volume compares how many shares traded from `09:15 to 10:15` today **only** against `09:15 to 10:15` of past days — never against full past days!
2. **7 Weather Factors (`detect_market_condition`):** Measures market **Direction**, **Volatility** (VIX vs past year), **Opening Gap**, **Intraday Movement**, **Scheduled Events**, **Stock Participation** (at least 150 stocks, 65% moving together), and **Stress** (sudden panic).
3. **Why Volatility Still Reads `unknown` on `2026-11-27` (`MARKET_CONDITION_HISTORY.md`):**
   - Originally both NIFTY and VIX failed on `2026-11-27` because NIFTY lacked Sunday `2026-11-08`. After skipping the `10` weekend special sessions on 1 Dec 2026, NIFTY Direction now passes as **`bullish`**, **but Volatility still reads `unknown` (`83.3%` of past days)** because India VIX is missing `18` weekdays (most recently `2026-01-01`). Rather than guessing VIX volatility, Phase 3 blocks rules needing volatility until [fill_index_gaps.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/fill_index_gaps.py) fills those gaps!

#### Gaps & Where Wrong Outputs Come From in Phase 3
- **Gap:** Only `direction` and `volatility` were tested on long history; the other 5 weather factors (`opening`, `movement`, `events`, `participation`, `stress`) still need live intraday/breadth/event-calendar feeds to work for real! And [market_conditions.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/market_conditions.toml) numbers are still **proposed**.
- **"Why does the engine say market is unclear or unknown on a normal day?"** -> Check [detect_market_condition.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/analysis/detect_market_condition.py) and [MARKET_CONDITION_HISTORY.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/MARKET_CONDITION_HISTORY.md): missing even 1 NIFTY/VIX date, checking before `09:15` (`pre_open`), missing event calendars, or high stress locks out trading.
- **"Why don't indicators match another chart app at 10:03?"** -> Check [calculate_indicators.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/analysis/calculate_indicators.py): Abhi-AI-Trader ignores the half-finished candle until `10:05`.

#### All Files in Phase 3
- [market_conditions.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/market_conditions.toml), [calculate_indicators.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/analysis/calculate_indicators.py) (averages, volatility range, momentum, efficiency, VWAP, time-matched volume), [detect_market_condition.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/analysis/detect_market_condition.py) (7-factor market weather judge), [list_day_types.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/list_day_types.py) (2022–2024 day classifier), [fill_index_gaps.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/fill_index_gaps.py) (safe NIFTY/VIX weekday gap filler).

---

### Phase 4 — Checking Strategy Rules, Confidence & Calculating Safe Trade Size
**Status:** Logic Built; **Intentionally Outputs ZERO Trades Today (3 Owner Locks + Unbuilt Fact Gatherer)**

**Everyday Analogy:** A cautious financial planner who checks three things before recommending any purchase: *"Was this strategy officially signed off by the owner? How sure are we? And even if the trade immediately blows up at our worst stop-loss price — AFTER paying every government tax, GST, and slippage — will the total loss stay under our Rs 150/300 cap?"*

#### How It Works (Real Math vs Beginner Mistake!)
- **What happens RIGHT NOW if you run it:** Output is **0 suggestions**, because (1) no strategy cards sit in `strategies/approved/`, (2) confidence brackets aren't configured (`unproven` = **Rs 0** allowed risk), and (3) per-stock maximum rupee limit in [risk_limits.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/risk_limits.toml) is blank!
- **Suppose in the future** the owner approves 1 Medium-Confidence strategy (allowed max loss = **Rs 150**, max per stock = **Rs 30,000**, cash = **Rs 60,000**):
  - Stock `ABC` breaks above **Rs 500.00**, currently at **Rs 500.25**, with stop-loss at **Rs 495.00** (Rs 5.00 price risk per share).
  - **Wrong beginner math:** `150 / 5 = 30 shares`. (If stopped out, taxes + GST + slippage make you lose ~Rs 170 — OVER budget!)
  - **Phase 4 safe math:** Adds round-trip brokerage, STT, exchange, SEBI, stamp duty, 18% GST, and entry+exit slippage (say ~Rs 0.65/share). True worst-case loss = `Rs 5.65/share`. So the calculator shrinks your order strictly down to **26 shares** (`Rs 13,006.50` total position; worst-case loss ~`Rs 147 <= Rs 150`).
  - Next stock `DEF` checked in the same minute sees **Rs 46,993.50** remaining cash, **Rs 753** left in the Rs 900 daily loss jar, and **1** remaining slot out of max **2** open trades!
  - **Anti-tampering:** Even if someone passes fake `"market is bullish"` flags into the suggester, it wipes them out and uses Phase 3's genuine market weather reading!

#### Gaps & Where Wrong Outputs Come From in Phase 4
- **Gap:** Nothing collects live stock price/tick-step/sector/liquidity or account cash yet; no F&O sizing; no check that potential reward beats taxes; per-stock cap blank; no approved cards or confidence numbers yet.
- **"Why did 2 stocks that both looked good get rejected?"** -> Either **buy and short strategies clashed on the same stock** (clashes cancel BOTH directions in [match_and_rank.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/strategies/match_and_rank.py)), Candidate #1 reserved the daily loss/sector/open-trade room ([check_limits.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/risk/check_limits.py)), or a `block_if` condition was **unknown**.
- **"Why did an edited strategy stop working?"** -> [strategy_registry.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/strategies/strategy_registry.py) detects any unapproved edit via its sealed fingerprint!

#### All Files in Phase 4
- [approved/README.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/strategies/approved/README.md), [strategy_registry.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/strategies/strategy_registry.py) (approved card vault), [opening_range_breakout.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/strategies/opening_range_breakout.py) (ORB signal facts), [match_and_rank.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/strategies/match_and_rank.py) (rule matcher & clash blocker), [confidence_levels.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/risk/confidence_levels.py) (confidence grades — currently empty!), [calculate_trade_size.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/risk/calculate_trade_size.py) (cost-aware share calculator + independent double-check), [check_limits.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/risk/check_limits.py) (daily/sector/pause limits), [make_suggestions.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/make_suggestions.py) (master suggestion coordinator).

---

### Phase 5 — Practice Orders, Syncing & Watching Open Trades
**Status:** Simulated Paper Broker & Trade Guard Built; **Real Kotak Order Wiring Unbuilt + 2 Safety Gaps**

**Everyday Analogy:** A careful pilot who ONLY practices in a flight simulator (real cockpit controls are physically locked off!), writes down every button press in the black-box diary *before* touching a switch, refuses to fly if any earlier switch status is unknown, and **always cancels the backup parachute before pulling the main release — never firing two exits at once!**

#### How It Works (Simple Examples)
1. **Real Broker Hard-Locked Off:** [order_manager.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/execution/order_manager.py) checks who it's talking to — if you plug in anything other than the memory practice simulator, it immediately shuts down with an error.
2. **The Lost-Phone-Line Example:** Suppose you try to buy 20 shares, but only **8 fill** or your internet freezes mid-call (`unknown` state). The engine writes `"sending"` to the diary *before* calling, so on recovery it knows an answer went missing and **locks all new entries forever** until either broker sync confirms what happened or you manually sign off `"NOT AT BROKER"`. Meanwhile, `protect()` immediately puts an 8-share stop-loss on those 8 uncovered shares!
3. **"One Exit, Never Two" Rule (Especially Important for Kotak!):** Kotak doesn't offer automatic bracket/cover orders (`STAGE_1_FINDINGS.md`). If you already have a Rs 495 stop-loss waiting at the broker and the `15:10` closing bell triggers an exit, firing a normal sell order blindly could execute BOTH orders and accidentally leave you short! So `close_position` **cancels the stop-loss first, waits until the broker confirms it's cancelled**, and only THEN sends a price-capped exit! If the exit gets rejected, it immediately restores the protective stop.
4. **Open-Trade Guard Priorities ([watch_open_trades.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/position_guard/watch_open_trades.py)):**
   - **Hard stop-loss:** Fires immediately (never waits for AI or news!).
   - **Time exit (`15:10`):** Fires **even if the live price feed dies**.
   - **Adverse news exit:** Only triggers when **all three** agree: reliable high-impact news, against your trade, AND price actually starts moving against you (otherwise it only warns you).
   - **50% Loss Warning:** Alerts you once losses cross halfway (`0.5`) toward your planned stop, or if quotes go older than `5` seconds. Every trade is watched separately so one broken stock never blinds the rest.

#### Gaps & Where Wrong Outputs Come From in Phase 5
- **Gap:** [kotak_orders.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/execution/kotak_orders.py) is completely unbuilt; real auto orders may be blocked unless Kotak confirms "tech-savvy retail investor" status (`STAGE_1_FINDINGS.md`).
- **Gap (`PROJECT_STATUS.md` line 119):** `OrderManager` itself does NOT repeat the daily/capital limit check right before sending (must be added before any future live automation). Also trailing stops & spike/flicker warnings aren't built yet.
- **"System refuses to lower my stop-loss"** -> Intentional safety lock: stops can **only tighten** (move closer to save money), never widen risk!

#### All Files in Phase 5
- [simulated_broker.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/execution/simulated_broker.py) (in-memory paper simulator), [order_manager.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/execution/order_manager.py) (order gatekeeper & stop/exit guard), [reconcile_with_broker.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/execution/reconcile_with_broker.py) (local diary vs broker checker), [exit_rules.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/position_guard/exit_rules.py) (stop/time/news exit rules), [price_warnings.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/position_guard/price_warnings.py) (50% drawdown & stale-price warnings), [watch_open_trades.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/position_guard/watch_open_trades.py) (isolated open-trade monitor).
- **Empty Placeholder:** [kotak_orders.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/execution/kotak_orders.py).

---

### Phase 6 — The Offline Test Lab, Loss Studies, Swing, F&O & IPO Tool
**Status:** Intraday & F&O Tests Done (All Failed Marks); **Swing Real Test Blocked; IPO Tool Tested on Synthetic PDFs Only**

**Everyday Analogy:** A crash-test track with locked gates. Before any strategy is allowed near Phase 4, it must prove it makes money on `2022–2024` AFTER realistic Indian brokerage, STT, GST, and slippage — while the `2025–2026` test track stays locked behind a sealed gate so nobody can cheat by tweaking rules to fit the final exam!

#### What Was Tested & What Happened
1. **Intraday Stock Lab (`backtesting/` + `tools/`):**
   - Uses [orb_test.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/orb_test.toml) (`Rs 60,000` capital, `Rs 150` risk, `0.05%`/`0.10%` slippage, full NSE charges, stop-first tie-break if entry and stop hit in the same minute).
   - **ORB first test (`2022–2024`):** Lost **-Rs 99,209** (normal slippage) and **-Rs 135,643** (higher slippage), **1,889** trades, **11.6%** win rate, **714** trades stopped out inside the same minute! Follow-up variants `A–H` + `X` all failed (`2025–2026` stays locked).
   - **Old 6 Strategy Groups (`105` versions) & Refinements (`48` versions):** **0 passed**!
   - **Anti-Cheat Future Scrambler ([future_data_check.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/future_data_check.py)):** Scrambled future prices on **39 days across 149 versions** (`459,546` comparisons) — caught synthetic cheaters cleanly with **0 leaks** (note: only checked those 39 days & old intraday engine, not other engines/years).
2. **Loss Study & Patches (`research_losses/`):**
   - Classified 2022–2023 losses into 4 clear buckets (*Costs ate the gain*, *Reversal*, *Small gain then lost*, *Wrong from the start*), then tested `28` patches (`C`/`N`/`R`/`A`) — **0 passed and 0 reached the 8%/month goal**.
3. **Short-Term Swing Delivery Lab (`research_short/`):**
   - Built and unit-tested, **blocked from real data** because [swing_test.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/swing_test.toml) still says `charges_confirmed = false` AND `data/corporate_actions/` is empty.
4. **F&O Daily Lab (`research_fno/`):**
   - Tested `54` versions (`2022–2024`): only `NIFTY V2` met profit marks (`153` trades, Rs 1.24 lakh needed), **yet rejected as NOT tradable** due to unlimited short-option loss risk; all `16` follow-ups failed. [Check Kotak FnO Data.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Check%20Kotak%20FnO%20Data.bat) hasn't been run during live market hours yet.
5. **IPO Prospectus Checker (`ipo_analysis/`):**
   - Downloads a prospectus from `sebi.gov.in`, `nseindia.com`, or `bseindia.com` (or local PDF), indexes pages into a reading map (`where_to_look.md`) + blank `figures.toml`, lets **you** manually verify numbers + exact PDF page citations, and runs `14` rule checks (`12` for lenders) to output **`APPLY`** or **`DENY`**. Tested on fake synthetic PDFs only — not tested on real prospectuses yet!

#### Gaps & Where Wrong Outputs Come From in Phase 6
- **"Why won't `2025–2026` tests run?"** -> [unused_data_test.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/unused_data_test.py) locks the final period until `2022–2024` genuinely passes.
- **"Why didn't Swing tests run?"** -> Missing splits/bonuses files and unconfirmed delivery brokerage in [swing_test.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/swing_test.toml).

#### All Files in Phase 6
- **Backtesting (`backtesting/`):** [load_history.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/load_history.py), [month_saves.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/month_saves.py), [prepare_test_days.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/prepare_test_days.py), [trading_costs.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/trading_costs.py), [test_settings.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/test_settings.py), [test_record.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/test_record.py), [unused_data_test.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/unused_data_test.py), [run_backtest.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/run_backtest.py), [orb_refinements.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/orb_refinements.py), [old_strategy_rules.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/old_strategy_rules.py), [old_refinements.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/old_refinements.py), [future_data_check.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/backtesting/future_data_check.py), plus [orb_test.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/orb_test.toml).
- **Runners & `.bat` Shortcuts:** [run_orb_test.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/run_orb_test.py), [run_orb_refinement.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/run_orb_refinement.py), [run_old_strategies_test.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/run_old_strategies_test.py), [run_all_strategies_refinement.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/run_all_strategies_refinement.py), [run_future_data_check.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/run_future_data_check.py), [Check January 2022.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Check%20January%202022.bat), [Run Strategy Refinement.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Run%20Strategy%20Refinement.bat).
- **Loss, Swing, F&O & IPO (`research_*`, `ipo_analysis/`):** [study_losses.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_losses/study_losses.py), [patch_losses.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_losses/patch_losses.py) + [Run Loss Patch Test.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Run%20Loss%20Patch%20Test.bat); [swing_test.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/swing_test.toml), [check_daily_data.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_short/check_daily_data.py), [corporate_actions.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_short/corporate_actions.py), [load_daily_prices.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_short/load_daily_prices.py), [swing_rules.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_short/swing_rules.py), [swing_portfolio.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_short/swing_portfolio.py), [run_swing_test.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_short/run_swing_test.py), [swing_report.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_short/swing_report.py); [check_kotak_fno_data.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_fno/check_kotak_fno_data.py) + [Check Kotak FnO Data.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Check%20Kotak%20FnO%20Data.bat), [fno_daily_test.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_fno/fno_daily_test.py), [fno_refine.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/research_fno/fno_refine.py); [IPO Analysis.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/IPO%20Analysis.bat), [analyse_ipo.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/ipo_analysis/analyse_ipo.py), [fetch_prospectus.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/ipo_analysis/fetch_prospectus.py), [read_prospectus.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/ipo_analysis/read_prospectus.py), [ipo_checks.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/ipo_analysis/ipo_checks.py).

---

### Phase 7 — The Private Browser Dashboard & Unbuilt Future Rooms
**Status:** Local Dashboard Runs on Your PC Only; **Most Screens Are Sample Views + 12 Unbuilt Stub Files**

**Everyday Analogy:** A private control-room window locked to your own computer screen (`127.0.0.1:8890`), guarded by a password with a 60-second lockout after 5 wrong guesses. Right now **only the wall breaker switch (Emergency Stop) and the download/test status gauge are wired to real cables** — the other monitors on the desk play sample demo slides so you can preview the design.

#### Gaps & Where Wrong Outputs Come From in Phase 7
- **Contradictory Screen Problem (`SystemPage` vs `HistoryPage`):** [controls.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/dashboard/controls.py) reads real `orb_record.jsonl`, so **System** shows *"Failed the first period"*, while **History** shows hardcoded mockup text *"Not tested yet"* from [sampleData.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/services/sampleData.ts)!
- **Sample Cards (`SAMPLE-A`..`D`):** Today, Open Trades, Safety Limits, History, and the 5 Market Section screens intentionally display sample data (notice the `SAMPLE DATA` warnings).
- **Dashboard Safety Gaps:** No 2FA authenticator, plain HTTP (local PC only), and no **"Close All Open Trades"** button yet.
- **12 Unbuilt Future Rooms Here (+ 7 earlier stubs = 19 total Python placeholders, plus deployment):** AI gateway & formats (`ai/`), all news watchers/checkers (`news/`), morning/EOD/urgent emails (`reports/`), performance reviewer (`evaluation/`), research helper (`research/`), outside monitor (`monitor/`), and server setup (`deploy/`) are blank stubs.

#### All Files in Phase 7 & Workspace Docs
- **Server (`tools/`, `dashboard/`):** [Open Dashboard.bat](file:///c:/Users/User/Desktop/Abhi-AI-Trader/Open%20Dashboard.bat), [open_dashboard.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/open_dashboard.py), [login.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/dashboard/login.py) (5 tries -> 60s lock, 8-hr session), [controls.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/dashboard/controls.py), [web_app.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/dashboard/web_app.py).
- **Frontend UI (`frontend/`):** [package.json](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/package.json), [index.html](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/index.html), [vite.config.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/vite.config.ts), [tsconfig.json](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/tsconfig.json), [main.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/main.tsx), [App.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/App.tsx), [screenData.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/types/screenData.ts); services ([agentInfo.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/services/agentInfo.ts), [dashboardApi.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/services/dashboardApi.ts), [marketSections.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/services/marketSections.ts), [sampleData.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/services/sampleData.ts), [screenDataSource.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/services/screenDataSource.ts)); pages ([LoginPage.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/pages/LoginPage.tsx), [TodayPage.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/pages/TodayPage.tsx), [OpenTradesPage.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/pages/OpenTradesPage.tsx), [SafetyPage.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/pages/SafetyPage.tsx), [SystemPage.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/pages/SystemPage.tsx), [HistoryPage.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/pages/HistoryPage.tsx), [AgentsPage.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/pages/AgentsPage.tsx), [SectionPage.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/pages/SectionPage.tsx)); components ([StopPanel.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/StopPanel.tsx), [SuggestionCard.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/SuggestionCard.tsx), [StatTile.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/StatTile.tsx), [display.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/display.tsx), [SafePicture.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/SafePicture.tsx), [MotionToggle.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/MotionToggle.tsx), [Background.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/Background.tsx), [Backdrop.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/Backdrop.tsx), [AgentScene.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/AgentScene.tsx), [Icon.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/Icon.tsx), [Logo.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/components/Logo.tsx)); styles ([theme.css](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/styles/theme.css), [layout.css](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/styles/layout.css), [components.css](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/styles/components.css), [motion.css](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/styles/motion.css)); UI test [screens.test.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/tests/screens.test.tsx).
- **Empty Placeholders (`ai/`, `news/`, `reports/`, `evaluation/`, `research/`, `monitor/`, `deploy/`):** [answer_formats.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/ai/answer_formats.py), [gemini_gateway.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/ai/gemini_gateway.py), [watch_news.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/news/watch_news.py), [check_authenticity.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/news/check_authenticity.py), [news_triggers.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/news/news_triggers.py), [analyse_news.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/news/analyse_news.py), [morning_report.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/reports/morning_report.py), [end_of_day_email.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/reports/end_of_day_email.py), [urgent_alerts.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/reports/urgent_alerts.py), [performance_report.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/evaluation/performance_report.py), [research_assistant.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/research/research_assistant.py), [outside_monitor.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/monitor/outside_monitor.py), [deploy/README.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/deploy/README.md).
- **Project Docs & Housekeeping:** [README.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/README.md), [.gitignore](file:///c:/Users/User/Desktop/Abhi-AI-Trader/.gitignore), [make_file_guide.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tools/make_file_guide.py), plus docs inside `docs/`: [ARCHITECTURE.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/ARCHITECTURE.md), [PROJECT_STATUS.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/PROJECT_STATUS.md), [FILE_GUIDE.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/FILE_GUIDE.md), [HOW_TO_MAKE_CHANGES.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/HOW_TO_MAKE_CHANGES.md), [STAGE_1_FINDINGS.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/STAGE_1_FINDINGS.md), [PLATFORM_GAPS.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/PLATFORM_GAPS.md), [GAP_SEGMENTS.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/GAP_SEGMENTS.md), [DATA_QUALITY_REPORT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/DATA_QUALITY_REPORT.md), [MARKET_CONDITION_HISTORY.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/MARKET_CONDITION_HISTORY.md), [SAMPLE_DATA_REPORT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/SAMPLE_DATA_REPORT.md), [SAMPLE_DATA_REVIEW.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/SAMPLE_DATA_REVIEW.md), [SHORT_TERM_DATA_CHECK.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/SHORT_TERM_DATA_CHECK.md), [TARGET_SEARCH_PLAN.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/TARGET_SEARCH_PLAN.md), [STRATEGY_CANDIDATES.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/STRATEGY_CANDIDATES.md), [ORB_TEST_PLAN.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/ORB_TEST_PLAN.md), [ORB_RESULT_FIRST_PERIOD.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/ORB_RESULT_FIRST_PERIOD.md), [ORB_REFINEMENT_RESULT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/ORB_REFINEMENT_RESULT.md), [OLD_STRATEGIES_TEST_RESULT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/OLD_STRATEGIES_TEST_RESULT.md), [ALL_STRATEGIES_REFINEMENT_RESULT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/ALL_STRATEGIES_REFINEMENT_RESULT.md), [LOSS_STUDY_RESULT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/LOSS_STUDY_RESULT.md), [LOSS_PATCH_RESULT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/LOSS_PATCH_RESULT.md), [FUTURE_DATA_CHECK_RESULT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/FUTURE_DATA_CHECK_RESULT.md), [SHORT_TERM_TEST_PLAN.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/SHORT_TERM_TEST_PLAN.md), [DAY_TYPES_2022_2024.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/DAY_TYPES_2022_2024.md), [DAY_TYPE_TEST_PLAN.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/DAY_TYPE_TEST_PLAN.md), [FNO_DAILY_TEST_RESULT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/FNO_DAILY_TEST_RESULT.md), [FNO_REFINEMENT_RESULT.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/FNO_REFINEMENT_RESULT.md), [IPO_ANALYSIS_PLAN.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/IPO_ANALYSIS_PLAN.md), [MARKET_SECTIONS_PLAN.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/MARKET_SECTIONS_PLAN.md).

---

## 4. Quick Detective Guide: "Something Looks Wrong — Where Do I Look?"

| What Looks Wrong | Check This Phase | Simple Everyday Reason | Exact File to Inspect |
| :--- | :--- | :--- | :--- |
| **Outputs ZERO trades** | Phase 4 / 0 | No strategies passed research, confidence is empty (`Rs 0`), per-stock cap is blank, or Stop is active | [risk_limits.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/risk_limits.toml) & [stop_control.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/orchestrator/stop_control.py) |
| **Normal day marked "unclear / unknown"** | Phase 3 / 2 | NIFTY or India VIX is missing even 1 holiday/weekend date, OR time is before `09:15` | [MARKET_CONDITION_HISTORY.md](file:///c:/Users/User/Desktop/Abhi-AI-Trader/docs/MARKET_CONDITION_HISTORY.md) |
| **Fewer shares bought than expected** | Phase 4 | Taxes, GST, and slippage are added *before* sizing shares so worst-case loss never beats Rs 150/300 | [calculate_trade_size.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/risk/calculate_trade_size.py) |
| **Short sale tied up huge cash** | Phase 0 / 4 | Margin/borrowing is hard-locked off; shorts reserve 100% cash like buys | [positions.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/portfolio/positions.py) |
| **Blocked forever after internet blip** | Phase 5 / 0 | An order's status went `unknown`; engine won't risk a double order until synced or cleared manually | [order_manager.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/execution/order_manager.py) |
| **Latest 1-min/5-min candle missing** | Phase 3 | Intentionally hides half-finished bars so decisions never peek into the future | [calculate_indicators.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/analysis/calculate_indicators.py) |
| **Swing backtest won't run** | Phase 6 | Delivery fees unconfirmed AND no splits/bonus data loaded | [swing_test.toml](file:///c:/Users/User/Desktop/Abhi-AI-Trader/config/swing_test.toml) |
| **Dashboard shows `SAMPLE-A` or conflicts on ORB** | Phase 7 | Today/History use demo mockups; only Stop switch and System boxes read real files | [sampleData.ts](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/services/sampleData.ts) vs [controls.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/src/abhi_trader/dashboard/controls.py) |

---

## 5. What Automated Tests Verified

Running the Python test suite in our session verified **566 passing tests, 0 failures, 0 skipped** (`PROJECT_STATUS.md` records `570 passed` separately on 30 Nov) across:
- **Structure:** [test_project_is_organised.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/structure/test_project_is_organised.py)
- **Security:** [test_dashboard_login.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/security/test_dashboard_login.py), [test_kotak_key_safety.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/security/test_kotak_key_safety.py), [test_token_safety.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/security/test_token_safety.py)
- **Failure Drills:** [test_orders_and_protection.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/failure_drills/test_orders_and_protection.py), [test_stop_and_restart.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/failure_drills/test_stop_and_restart.py)
- **Core & Research Units:** [test_basics.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_basics.py), [test_journal_and_positions.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_journal_and_positions.py), [test_data_quality.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_data_quality.py), [test_minute_sample.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_minute_sample.py), [test_kotak_sample.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_kotak_sample.py), [test_analysis.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_analysis.py), [test_decision_path.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_decision_path.py), [test_full_run.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_full_run.py), [test_orb_backtest.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_orb_backtest.py), [test_orb_refinement.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_orb_refinement.py), [test_future_data_check.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_future_data_check.py), [test_swing_round.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_swing_round.py), [test_fno_daily.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_fno_daily.py), [test_ipo_analysis.py](file:///c:/Users/User/Desktop/Abhi-AI-Trader/tests/unit/test_ipo_analysis.py).
- **Frontend UI Test File (inspected, not run via Node):** [screens.test.tsx](file:///c:/Users/User/Desktop/Abhi-AI-Trader/frontend/src/tests/screens.test.tsx).
