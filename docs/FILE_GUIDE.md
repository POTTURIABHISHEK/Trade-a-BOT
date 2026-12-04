# File guide: what each file is for

**Made by `tools/make_file_guide.py`. Do not edit this page: edit the top of the code file, then run that tool.**

Code files: built 109, not built 12, partly built 14. 'Built' does not mean ready for trading: the top of each file states its limits.

## `backtesting/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `load_history.py` | Built | Reads the saved full download month by month and turns it into test days. | About three years of 1-minute data for hundreds of stocks does not fit in memory at once. | when the saved download layout or the rule for a normal session changes. | 5 |
| `month_saves.py` | Built | Saves a long test run's results after each finished month, and reads them back after a stop. | A stopped run must not lose all its work (it happened on 30 Nov 2026: low memory). | when a long run needs to keep something else. | 5 |
| `old_strategy_rules.py` | Built | The old tool's same-day strategy rules, rewritten, with one minute-by-minute trade replay. | The owner asked for the old strategies to be tested again, independently, on the new data. | do not change a rule after seeing its result; add a new version and say so in the plan. | 5 |
| `prepare_test_days.py` | Built | For one past day, chooses the stock list and the earlier-day facts the strategy may know. | A test that uses today's stock list or later prices would look better than real life. | when you want to change how test stocks are chosen. | 5 |
| `run_backtest.py` | Partly built | Replays past days minute by minute with the strategy's decision code, limits and costs. | A strategy must be proven before approval. | when you want to change how a test is run. | 5 |
| `test_record.py` | Built | Keeps a record of every test run, and decides whether a run is allowed. | Trying many versions and keeping only the best would make luck look like skill. | only to record more. Never delete lines from the record. | 5 |
| `test_settings.py` | Built | Reads config/orb_test.toml and refuses missing, unknown or impossible values. | A typing mistake must stop a test, not quietly change its result. | when you add a setting to config/orb_test.toml (add it here too). | 5 |
| `trading_costs.py` | Partly built | Calculates intraday share charges and makes each fill worse by an assumed slippage. | A profit before costs can be a loss after them. | when broker or tax charges change (numbers are in config/orb_test.toml). | 5 |
| `unused_data_test.py` | Partly built | Applies the pass marks to the first period, and allows the unused final period only after a pass. | Helps expose rules that only fit the past. | when you want to change the pass marks (numbers are in config/orb_test.toml). | 5 |

## `frontend/src/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `App.tsx` | Partly built | Asks for login, then lays out the screens: side menu, status bar, warnings and the screen viewed. | Nothing is shown before login, and the warnings that matter show on every screen. | when you want to add a screen or change the menu. | 8 |
| `main.tsx` | Built | Starts the screens in the browser. | It is the single starting point. | rarely; only when the way the screens start changes. | 8 |

## `frontend/src/components/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `AgentScene.tsx` | Built | Draws the system in 3D: matching glass modules around the master orchestrator's core, joined by data paths, with light pulses showing the order of work. | The design is easier to understand when you can see and turn it. | when you want the 3D view to look or move differently. | 8 |
| `Backdrop.tsx` | Built | Draws the moving 3D surface behind the screens. | Gives the screens depth. | when you want another background. Keep it quiet: words must stay easy to read. | 8 |
| `Background.tsx` | Built | Puts the dark background and its 3D surface behind a screen. | The 3D part loads after the screen, so it never delays the words and warnings. | when you want the background to be stronger or weaker. | 8 |
| `GrowthChart.tsx` | Built | Draws a share's month-end price and NIFTY's on one chart, both set to 100 at the start, with a legend, labels at the line ends and a hover readout. | "Did this share do better than simply holding the index?" is easiest to see as two lines. | when you want the chart to look different. Colours are --series-share and --series-index in styles/components.css. | 8 |
| `Icon.tsx` | Built | Draws the small line icons used in the menu and panels. | One matching set of icons, drawn in code, with no downloads from other sites. | when you add a screen or want another icon. | 8 |
| `IpoOpenNow.tsx` | Built | Works out from the bidding dates which IPOs can be applied for today (India date), how many days are left and the smallest amount one lot needs, and shows them as highlighted cards. | Owner (2 Dec 2026): the IPOs open to apply now must stand out, on Today and on New IPOs. | when you want the open-now cards to look or read differently. | 8 |
| `Logo.tsx` | Built | Draws the ABHI AI Trader mark: a dark tile with an "A" whose crossbar is a rising line. | One logo, drawn in code, so it stays sharp at every size. | when you want a different logo. Change public/favicon.svg (the browser tab picture) too. | 8 |
| `LookBackground.tsx` | Built | Paints the chosen look's moving scenery behind the screens (components/lookScenes.ts). | Part of the six approved looks. Built to stay smooth: drawn at a lower resolution, about 24 times a second, stopped while the window is hidden, and drawn once (still) when Motion is off. No blur is laid over it, which was the cause of the old lag. | when you want the scenery faster, slower, sharper or softer. | 8 |
| `MotionToggle.tsx` | Built | Switches all movement on or off, and remembers the choice on this device. | Movement must never be forced on you, for comfort or on a slow device. | when you want to change how movement is switched. | 8 |
| `SafePicture.tsx` | Built | Catches a failure inside a picture and shows a plain message (or nothing) in its place. | A broken decoration must never take away the screens, their warnings or the Stop switch. | when you want another message. | 8 |
| `StatTile.tsx` | Built | Shows one key fact as a panel you can click through to its screen. | The most important facts can be read at a glance. Every tile shows real data (owner, 2 Dec 2026). | when you want the overview panels to look or behave differently. | 8 |
| `StopPanel.tsx` | Built | Shows whether Stop is on, and asks to switch it on or to resume. | Stopping must be quick and clear, and resuming must be hard to do by accident. | when you want to change the steps for stop or resume. | 8 |
| `SuggestionCard.tsx` | Built | Shows one trade suggestion with everything needed to judge it. | You place the trade yourself, so every number and the expiry must be clear. | when you want a suggestion to show something else. | 8 |
| `display.tsx` | Built | Small shared parts: a card, a coloured label, a list of reasons, and how a time is written. | Every screen then looks and reads the same. | when you want to change how these parts look or read. | 8 |
| `lookScenes.ts` | Built | Draws the moving scenery behind the screens for each of the six looks (Ridge Horizon, Neon City, Warp Tunnel, World Orbit, Crystal Light, Retro Grid), on a plain 2D canvas. | The owner approved these six looks in docs/design/ui_preview.html; this is the same drawing, built into the real dashboard (2 Dec 2026). | when you want a look's scenery to change. Scenery only: none of it shows market data. | 8 |

## `frontend/src/pages/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `AgentsPage.tsx` | Built | Shows the 3D system view, the list of agents, and the chosen one's job and how much is built. | You can see how the whole tool is meant to work, and what is still missing. | when you want this page to show something else. | 8 |
| `CapitalPage.tsx` | Built | The Money plan screen: the owner types the total, a reserve and, for each bucket (F&O, intraday, long term, short term, IPO, or any he adds), its amount, mode, trade and loss limits and what happens to profit. Python checks every edit as it is typed: it blocks what does not add up and lists risks, each of which the owner may keep by typing a reason. Saves named plans, moves money between buckets, and shows the change log. | The owner decides every number (docs/CAPITAL_ALLOCATION_PLAN.md); the tool proposes none. | when you want the money plan to show or ask for something else. The checks are in Python (src/abhi_trader/risk/capital_plan.py), never here. | 8 |
| `HistoryPage.tsx` | Built | Real records only: every intraday strategy test on past prices (clearly marked as tests, not money) and every long-term paper buy and sell from the paper record. | A failed test's result (for example -Rs 99,209) must never read as money lost (owner, 2 Dec 2026). | when you want this screen to look different. | 8 |
| `IpoPage.tsx` | Built | The New IPOs section: how many IPOs are found and scored (and why the rest are not), the IPOs open to apply today, one table of every IPO, and each IPO's 100-point rating (Excellent, Very Good, Good, Average or Worst), APPLY or AVOID, pros and cons, red flags and every metric with its note and source. | The owner wants the rating and its reasons on the IPO panel, judged the same way for every IPO, and every IPO shown must open when clicked (2 Dec 2026). | when you want this screen to look different. How the rating works: docs/IPO_ANALYSIS_PLAN.md, section 6. | 8 |
| `LoginPage.tsx` | Built | Asks for the password before any screen is shown. | Only you may use the dashboard and its Stop switch. | when the login steps change, such as adding the authenticator code. | 8 |
| `LongTermPage.tsx` | Built | The Long term section: a list of shares you can search, filter and sort by a measured fact, and a page per share with its returns beside NIFTY, year by year, dividends, largest fall, data warnings, and the deciding factors (technical, fundamental, management calls, news) each with its reason. Also the long-term PAPER trading panel (long_term/paper_long_term.py): paper money, open paper positions, every paper buy and sell, the plan for the next month-end, and a button that runs paper trading now (it also runs by itself every weekday evening). Paper only: no real orders. | Long-term holding needs facts measured the same way for every share, with gaps shown honestly. | when you want this screen to look different. How figures are worked out: docs/LONG_TERM_PLAN.md. | 8 |
| `LooksPage.tsx` | Built | Lets you pick one of the six looks for the dashboard. Each card shows a picture of the look; the pick takes effect at once and is remembered on this PC. | The owner approved six selectable looks (docs/design/ui_preview.html) and asked to choose between them. | when you want the picker to look different. The looks themselves: services/looks.ts, styles/looks.css. | 8 |
| `OpenTradesPage.tsx` | Built | Lists what is open now, real records only: the long-term PAPER positions with their gain or loss since bought. Intraday trades appear here once an intraday rule is approved and paper traded. | Owner (2 Dec 2026): no made-up trades; show the real paper positions from now on. | when you want this screen to look different. | 8 |
| `SafetyPage.tsx` | Built | Shows the Stop switch and each money limit with where today stands. | You must see at once whether new trades are blocked, and why. | when you want the safety screen to show something else. | 8 |
| `SectionPage.tsx` | Built | Shows one market section: its true state, what exists, what it will show and what it still needs. | You can see all five sections and tell what works and what does not. | when you want these screens to look different. The words are in services/marketSections.ts. | 8 |
| `SystemPage.tsx` | Built | Shows the real state of this PC's tool: the data download, the strategy test, whether news is being collected, and the Stop switch. | You can see progress without opening files or windows. | when Python reports something new. | 8 |
| `TodayPage.tsx` | Built | The first screen, real data only: the Stop switch, IPOs open to apply today (highlighted), the long-term paper trading money, and whether the intraday strategy may make suggestions yet. | Owner (2 Dec 2026): no made-up figures; show what is happening now and highlight what needs a look. | when you want the first screen to show something else. | 8 |

## `frontend/src/services/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `agentInfo.ts` | Built | Lists the agents of the design, what each one does and how much of it is built. | The 3D view must tell the truth: a planned part must not look like a working one. | whenever docs/PROJECT_STATUS.md changes for one of these parts. | 8 |
| `dashboardApi.ts` | Built | Sends the screens' requests to the Python tool on this PC: log in, status, Stop and resume, and reading the saved long-term facts, long-term paper trading and IPO ratings, starting a long-term PAPER trading run, and reading, checking and changing the owner's money plan. | One place handles failures, so no screen ever treats a missing answer as success. | when Python gains a new request. | 8 |
| `looks.ts` | Built | The six looks you can pick for the dashboard, and remembers your pick on this PC. | The owner approved six selectable looks in docs/design/ui_preview.html (30 Nov 2026) and asked for them in the real dashboard (2 Dec 2026). | when you want to add, rename or reorder a look. Colours and shapes: styles/looks.css. | 8 |
| `marketSections.ts` | Built | Says, for each of the five market sections, what is built, what is not, and what comes next. | The screens must show the true state of each section, never a made-up figure. | when a section gains or loses something, or its state changes. Update AS_OF too. | 8 |
| `sampleData.ts` | Built | Holds made-up examples for designing the screens: a normal day, a No trade day and an urgent day. | The screens can be seen and checked before the Python side is connected. | when you want the screens to show another example situation. | 8 |
| `screenDataSource.ts` | Partly built | The one place the screens get their data from, and send Stop and resume. | Connecting more real data later then changes this file, not every screen. | when Python can send real suggestions and trades. | 8 |

## `frontend/src/tests/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `capital.test.tsx` | Built | Checks the Money plan screen: every number is the owner's to type, what Python blocks cannot be saved, a warning is kept only with a typed reason, a save is shown as done only when Python confirms it, and a missing or silent Python side is never shown as a plan. | A plan that looked saved when it was not, or a blocked plan that could be saved, would give the wrong limits to the tool. | when the Money plan screen's behaviour changes. | 8 |
| `longTerm.test.tsx` | Built | Checks that the Long term screen shows only measured facts: unknown figures say "not known", warnings are shown, nothing says buy or sell, and a missing or silent Python side is never shown as data. | A blank shown as 0%, or a hidden price break, would mislead a long-term decision. | when the Long term screen's behaviour changes. | 8 |
| `screens.test.tsx` | Built | Checks the safety behaviour of the screens. | A screen that hides an urgent trade, or pretends Stop worked, would be dangerous. | when a screen's safety behaviour changes. | 8 |

## `frontend/src/types/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `capitalData.ts` | Built | The shapes of the owner's money plan as Python sends and receives it. | One place says what a bucket, a plan, a warning and a check answer look like. | when src/abhi_trader/risk/capital_plan.py changes what it sends. | 8 |
| `ipoData.ts` | Built | The shape of data/ipo/ratings.json, matching what ipo_analysis/ipo_scorecard.py writes. | The New IPOs screen reads this file; a wrong field name would show blanks as if they were facts. | when ipo_scorecard.py writes a field differently. Keep both in step. | 8 |
| `longTermData.ts` | Built | The shape of the long-term facts, matching what long_term/build_long_term_facts.py writes, and of the paper trading summary written by long_term/paper_long_term.py (paper.json). | The Long term screen reads these files; a wrong field name would show blanks as if they were facts. | when build_long_term_facts.py writes a field differently. Keep both in step. | 8 |
| `screenData.ts` | Built | Describes the shape of everything the screens show. | The screens and the Python side must agree on the data, and TypeScript then catches mistakes. | when the Python side sends something new or renames something. | 8 |

## `monitor/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `outside_monitor.py` | Not built | Alerts you if the server stops reporting. | A stopped server cannot report its own failure. | when you want to change how silence is detected. | 9 |

## `src/abhi_trader/ai/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `answer_formats.py` | Built | Defines the exact shape of Gemini's news answer and turns a raw answer into a checked one: only known fields, only allowed words, only authorised sources, and each event marked AUTHENTIC or not by code (never by the AI). | Badly formed answers must be rejected; the AI must not be able to mark its own claim as confirmed. | when you want to add or remove a field in the AI answer (and the prompt in news/analyse_news.py). | 7 |
| `gemini_gateway.py` | Built | The only door to the AI service (Google Gemini). Sends one question with Google Search switched on, within a time limit, counts the requests made today (and stops at the limit), and returns the answer text together with the web sites Google actually searched (so code can check that a cited source was really read, not invented). When Google Search is refused (no search quota on the key), it asks once more with Gemini's URL reader on the authorised pages the caller gives, so Gemini then reads only those pages. | One place controls AI speed, cost and failures. Owner (3 Dec 2026): Gemini only, used for news and for complex cases where a decision is needed; only authorised sources (config/authorised_sources.toml). | the model and limits in config/ai_settings.toml; the key in .env as GEMINI_API_KEY=... | 7 |

## `src/abhi_trader/analysis/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `calculate_indicators.py` | Built | Calculates trend, momentum, price levels, volume, volatility and liquidity. | Strategies need these measurements. | when you want to add or change an indicator. | 4 |
| `detect_market_condition.py` | Built | Describes the day on the seven agreed factors, or says unclear. | Each strategy is allowed only in certain conditions. | when you want to add a market condition or change how it is measured (numbers are in config/market_conditions.toml). | 4 |

## `src/abhi_trader/dashboard/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `controls.py` | Partly built | Does what the screens ask: Stop and resume, and reads the real state of this PC's tool. | You must be able to take control, and see true progress without opening files. | when you want to change what a button does or what the System page shows. | 8 |
| `login.py` | Partly built | Checks the dashboard password and remembers who is logged in. | Only you may get in. | when you want to change login rules. To change the password, edit the .env file. | 8 |
| `web_app.py` | Partly built | Serves the screens to this PC and answers their requests: log in, status, Stop and resume, the saved long-term facts and paper trading and the saved IPO ratings (read only). Starts the long-term PAPER trading run on request (it never sends an order). | The password must be checked by Python, not by the browser. | when you want to add a request the screens can make. | 8 |

## `src/abhi_trader/data_quality/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `check_data.py` | Built | Rejects old, missing, repeated, impossible or disagreeing data. | A good rule with bad data still makes a bad trade. | when you want to change how old or incomplete data may be (numbers are in config/data_checks.toml). | 3 |
| `check_minute_sample.py` | Built | Checks 1-minute candles for gaps and impossible values, compares each day with the NSE daily figures, and counts how often one candle cannot show whether entry or stop came first. | New data must be shown to be usable before a large download or any strategy test. | when you want another check on new price data. | 3 |
| `clean_minute_day.py` | Built | Prepares one stock's 1-minute candles for one day by fixed rules, counting every change. | The test, and later paper and suggestions, must treat faulty candles in the same stated way. | only with the owner's approval and before seeing results: it changes what the strategy sees. | 5 |

## `src/abhi_trader/evaluation/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `performance_report.py` | Not built | Compares test, paper and real results, and delays. | Shows whether to move forward, pause or stop. | when you want to add a performance measure. | 9 |

## `src/abhi_trader/execution/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `kotak_orders.py` | Not built | Talks to Kotak to place, change and cancel orders. Stays switched off until approved. | Keeps all broker order code in one place. | when you want to follow a change in Kotak's order service. | 6 |
| `order_manager.py` | Built | Sends, tracks, protects and closes orders: no repeats, no second exit, unknown results held. | Orders can be rejected, partly filled or lost, and a wrong repeat can open an unwanted trade. | when you want to change how orders are protected or closed. | 6 |
| `reconcile_with_broker.py` | Built | Compares our records with the broker's orders, fills and positions, and lists every difference. | After a restart or lost reply, the broker is the fact. | when you want to change what is compared. | 6 |
| `simulated_broker.py` | Built | Pretends to be the broker, including rejections, lost replies and partly filled orders. | Order handling must be proven without real money. | when you want to make the pretend broker more realistic. | 6 |

## `src/abhi_trader/news/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `analyse_news.py` | Built | When news_triggers.py finds HIGH-IMPACT headlines (and only then), asks Gemini to check them against authorised sources (config/authorised_sources.toml) using Google Search, checks the answer (ai/answer_formats.py: only known fields, only authorised sources that were really searched, AUTHENTIC decided by code), records it, and gives the VETO: - a new entry is BLOCKED when an AUTHENTIC, HIGH-impact event goes against it; - Gemini can never create, enlarge or keep a trade; with no trigger, or when Gemini is slow, down or badly formed, nothing is blocked and the tested price rules decide (docs/ARCHITECTURE.md 11-12). | Owner (3 Dec 2026): Gemini for news and for decisions; veto only; authorised data only; the key is used only when there is high impact. | the prompts below; the veto rule in veto() (note any change in docs/NEWS_PLAN.md). | 7 |
| `check_authenticity.py` | Built | Says whether a web address is an authorised source (official or major press, from config/authorised_sources.toml) and whether a set of sources makes a point AUTHENTIC: at least one official source, or at least two different press outlets. | Rumours must never cause a decision. Owner (3 Dec 2026): Gemini must use authorised data only. | the lists in config/authorised_sources.toml. | 7 |
| `news_triggers.py` | Built | Decides, without any AI and at no cost, whether the saved headlines hold something HIGH IMPACT. Only then is Gemini asked (owner, 3 Dec 2026: "when high impact is there, then only trigger the Gemini key"). Two kinds of trigger: - MARKET (NIFTY trades): a relevant headline since the previous close that names a high-impact event and is strongly worded (score +-0.5 or beyond), or comes from an official feed (RBI, SEBI); - SHARE (long-term buys): a headline about that share in the last 30 days that names a serious event (fraud, raid, default, insolvency, auditor or CFO quits, pledge invoked, SEBI order, ...). | AI runs only when triggered (docs/ARCHITECTURE.md section 12); quiet days cost nothing. | the word lists below (note the change in docs/NEWS_PLAN.md). | 7 |
| `watch_news.py` | Built | Collects news continuously and removes repeats: every few minutes on market days and every half hour at other times (config/news_watch.toml) it reads the approved RSS feeds and saves each new headline once. After every round it writes data/news_live/watch_state.json (when it last read the feeds, how many were new, which feeds failed), so the System screen can say whether news is really being collected. A feed that fails, or any error, never stops the loop. | News must be ready before an urgent decision (owner, 4 Dec 2026: collect around the clock, not only at the paper checks). It uses no AI and costs nothing; Gemini is still asked only on a high-impact trigger. | how often, in config/news_watch.toml; which feeds, in sources/news_feeds.py. | 7 |

## `src/abhi_trader/orchestrator/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `make_suggestions.py` | Built | Runs the decision steps in order and returns trade suggestions, or "No trade" with the reasons. | One place decides the order of the checks, and records every decision. | when you want to change what a suggestion shows or the order of the checks. | 6 |
| `safe_start.py` | Built | The checks run at every start, before any new entry may happen. | After a crash the tool must find out what really happened before it does anything new. | when you want to add a start-up check. | 2 |
| `schedule.py` | Not built | Says when each job starts, using the trading times setting and holidays. | Keeps all timing in one place. | when you want to add or move a scheduled job. | 8 |
| `single_instance.py` | Built | Lets only one copy of the tool run on this computer with the same runtime folder. | Two copies could send the same order twice. | when you want to change how copies are blocked. | 2 |
| `stop_control.py` | Built | The Stop switch. Stop blocks NEW entries and keeps protection and exits allowed. | You must be able to stop new trading even if other parts are broken. | when you want to change what Stop blocks. | 2 |
| `trading_day.py` | Not built | Runs each step of the trading day and enforces time limits. | Without one controller, steps could run late or in the wrong order. | when you want to change the order of steps. | 8 |

## `src/abhi_trader/portfolio/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `journal.py` | Built | Saves every decision and order before and after acting. | Needed to recover after a crash and to explain each trade. | when you want to record more detail. | 2 |
| `positions.py` | Built | Keeps current cash, positions and profit or loss. | Limits depend on knowing the true position. | when you want to change how profit or loss is calculated. | 2 |

## `src/abhi_trader/position_guard/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `exit_rules.py` | Partly built | Decides whether an open trade must be closed now, and only lets a stop move to reduce risk. | A late exit, or a stop that is loosened, can increase a loss. | when you want to change when trades are closed. | 6 |
| `price_warnings.py` | Partly built | Raises warnings about an open trade: no fresh price, half the planned loss, unconfirmed bad news. | This is part of the first safeguard: tell the owner before the stop is reached. | when you want to change when a warning is raised (the half-loss share is in config/trading_rules.toml). | 6 |
| `watch_open_trades.py` | Partly built | Checks every open trade once: what to do now, and which warnings to show. | Open trades need attention even when news or AI is slow, and one bad trade must not hide others. | when you want to change what is checked for each open trade. | 6 |

## `src/abhi_trader/reports/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `end_of_day_email.py` | Not built | Sends trades, reasons, profit or loss after charges, errors and AI use. | This is your daily record of what happened. | when you want to change the daily email. | 8 |
| `morning_report.py` | Not built | Builds the 8:30 AM events, stock lists and market view. | You see what the tool sees before the market opens. | when you want to change the morning report. | 8 |
| `urgent_alerts.py` | Not built | Sends Telegram and email alerts at once. | An evening email is too late for an urgent problem. | when you want to add an alert type or channel. | 8 |

## `src/abhi_trader/research/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `research_assistant.py` | Not built | Uses AI to study difficult cases and suggest changes. | Complex problems need time that live trading does not have. | when you want to change what is studied after hours. | 12 |

## `src/abhi_trader/risk/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `calculate_trade_size.py` | Built | Calculates the quantity from risk, stop distance, charges, cash and liquidity. | Wrong size is how a small mistake becomes a big loss. | when you want to change the size formula (amounts are in config/risk_limits.toml). | 6 |
| `capital_plan.py` | Partly built | Holds the owner's own money plan: how much of the total each bucket (F&O, intraday, long term, short term, IPO, or any he adds) may use, and each bucket's trade and loss limits. Checks that it adds up (blocks), lists risks (warnings the owner may keep with a reason), saves named plans with a change log, moves money between buckets, and answers "may this bucket take a new entry?". | The owner decides every number (docs/CAPITAL_ALLOCATION_PLAN.md); the tool proposes none. The same rupee must never be counted in two buckets. | the checks here; the starting buckets and warning facts in config/capital_allocation.toml. | 6 |
| `check_limits.py` | Built | Checks daily loss, total fall, position, sector and trade-count limits, and re-checks a size. | It has the final say on every new trade. | when you want to add a new kind of limit (amounts are in config/risk_limits.toml). | 6 |
| `confidence_levels.py` | Partly built | Gives High, Medium, Low or Unproven from a rule's measured results. | Confidence must be earned, not guessed. | when the numbers that define each level are approved. | 6 |

## `src/abhi_trader/shared/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `clock.py` | Built | Gives the correct India time and lets tests replay a past time. | Wrong time can mean wrong trades. | when you want to change time checks. | 2 |
| `database.py` | Built | Connects to the database: a single file (SQLite) for development, PostgreSQL on the server. | One place for all storage access. | when you want to change the database. | 2 |
| `message_formats.py` | Built | Defines what each agent sends to the next, with time, expiry and status. | A broken or old message must be refused. | when you want to add information to a message. | 2 |
| `money.py` | Built | Does exact money, price step and lot size calculations. | Rounding errors must not affect size or limits. | when you want to change rounding rules. | 2 |
| `settings.py` | Built | Reads the six files in config/ and refuses wrong, missing, unknown or contradicting values. | A typing mistake in a limit must stop the tool, not silently change how much money is risked. | when you add a setting to a config file (add it here too, or loading will fail on purpose). | 2 |

## `src/abhi_trader/sources/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `exchange_filings.py` | Not built | Gets official company announcements and event dates. | Official filings are the most trusted news. | when you want to change filing sources. | 3 |
| `global_markets.py` | Not built | Gets GIFT Nifty, US and Asian markets, crude oil and dollar-rupee. | They help describe the market before and during the day. | when you want to add or remove a global market. | 3 |
| `kotak_history.py` | Built | Asks Kotak for past price candles and for its public list of instruments (read-only). | Strategy testing needs finer price history than the saved 15-minute files. | when Kotak changes its history request, reply or instrument list. | 3 |
| `kotak_prices.py` | Not built | Receives live prices from Kotak. | Decisions and protection need current prices. | when you want to change how live prices are received. | 3 |
| `market_history.py` | Partly built | Reads the saved past prices and recorded live quotes in data/. | Testing and indicators need history. | when you want to add or replace a history provider. | 3 |
| `news_feeds.py` | Built | Gets headlines from approved RSS feeds (titles and links only, GET without any key), scores each one from -1 to +1 with a fixed word list, and says why it matters (tags). Every headline is kept once with the time the tool first saw it, the words that gave its score and its tags, so what the tool "took" can always be read back. | The owner wants news in the system (docs/NEWS_PLAN.md). It is shown and recorded; it changes no decision until it passes the test in that plan. | FEEDS to add or remove a source; POSITIVE / NEGATIVE to change the word lists (a change makes old and new scores differ: note it in docs/NEWS_PLAN.md). | 3 |
| `upstox_history.py` | Built | Asks Upstox for past price candles (read-only) and turns the reply into candles. | Strategy testing needs finer price history than the saved 15-minute files. | when Upstox changes its history request or reply, or you want another candle size. | 3 |

## `src/abhi_trader/strategies/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `match_and_rank.py` | Built | Checks each rule's conditions against the known facts, and settles clashes between matches. | A rule trades only when every condition is really true. | when you want to change how matches are compared. | 5 |
| `opening_range_breakout.py` | Built | Turns each stock's first minutes into a buy or short setup and keeps the busiest ones. | The test, and later paper and suggestions, must use the same decision code. | when you want a new version of this idea (numbers are in config/orb_test.toml). | 5 |
| `strategy_registry.py` | Built | Reads the rule cards in strategies/approved/ and hands over only the ones that may be used. | Only approved strategies may trade, and a changed rule must lose its approval. | when you want to add information to a rule card. | 5 |

## `tools/`

| File | State | What it does | Why it is needed | Change it | Stage |
|---|---|---|---|---|---|
| `check_all_data.py` | Built | Runs the data checks over the copied data and writes docs/DATA_QUALITY_REPORT.md plus one result line per file in data/quality_results/. | Before any test of a strategy you must know which data can be trusted. | when you add a dataset or want another measurement in the report. | 3 |
| `check_index_prices.py` | Built | Checks the saved NIFTY daily prices: (1) no broken rows, (2) no missing NSE weekdays, (3) closes agree with two other readings from the saved options file. Writes docs/INDEX_PRICE_CHECK.md. | Every day label is worked out from these prices. | the limits below were written before the first run; do not loosen them to make a check pass. | 3 |
| `check_kotak_older_history.py` | Built | Asks Kotak whether it has 1-minute prices from before 2022, for three shares at a few dates, and writes docs/OLDER_HISTORY_CHECK.md with counts only. | The owner wants strategies tested on more years. First we must know whether the data exists. | when you want to ask about other dates. | 3 |
| `copy_old_data.py` | Built | Copies useful data from the old Abhi-Trading folder into data/ with clear folder names, checks every copy against the original, and writes data/DATA_CATALOG.md. | So you can see what each dataset is, where it came from and how far to trust it. | when you want to add or leave out a dataset (edit DATASETS below). | 3 |
| `cross_check_day_types.py` | Built | Cross-checks the day types for 2017-2024: (1) works out the labels again, separately, from raw prices; (2) compares each label with how the day ended; (3) looks for facts that are more common on reversed days than on days that held. Writes docs/DAY_TYPE_CROSS_CHECK.md and a day-by-day file. | The owner wants to know whether each day type behaved as decided, and why when it did not. | never change a definition below after seeing the result; add a new version and say so. | 4 |
| `day_check_screen.py` | Built | Answers the dashboard's Day check screen: what is saved, save a finished day's typed prices, make a day's call, and the note at the open. | The screen must follow exactly the same rules and files as "Live Day Check.bat". | when the screen needs another figure. The rules themselves live in live_day_check.py. | 8 |
| `describe_saved_days.py` | Built | Describes each past day's market direction and volatility from the saved NIFTY and India VIX files and writes docs/MARKET_CONDITION_HISTORY.md. | Shows how the proposed rules behave on real history before anything relies on them. | when you want another measurement in the report. | 4 |
| `download_kotak_history.py` | Built | Downloads the 1-minute history one test period needs from Kotak, a piece at a time, and can carry on after being stopped. It can also check January 2022 with one history request. | The approved strategy test needs about three years of prices for every stock that was among the busiest on any day. | when you want to change how the download pauses, resumes or stops. | 5 |
| `download_kotak_sample.py` | Built | Downloads a small 1-minute price sample from Kotak, checks how far back the history goes, saves the sample unchanged, checks it against the NSE daily files and writes docs/SAMPLE_DATA_REPORT.md. | Shows whether the data is usable before any large download or strategy test. | when you want other stocks or dates (config/sample_download.toml) or other history check dates. | 3 |
| `download_nse_daily.py` | Built | Downloads NSE's free end-of-day files for every weekday after the newest saved day: the share "bhavcopy" (all EQ, BE and BZ shares) and the index closes (NIFTY 50, India VIX). Keeps each download unchanged in data/daily_prices/nse_downloads/, writes the day in the project's own format to data/daily_prices/nse_official_daily_files/YYYYMMDD.csv and adds the NIFTY and VIX rows. | Owner (2 Dec 2026): long-term paper trading needs new daily prices, and the project had no downloader. | when NSE changes its file names or columns (URLS, BHAV_COLUMNS below). | 3 |
| `download_sample.py` | Built | Downloads a small 1-minute price sample from Upstox, saves it unchanged, checks it against the NSE daily files and writes docs/SAMPLE_DATA_REPORT.md. | Shows whether the data is usable before any large download or strategy test. | when you want other stocks or dates (config/sample_download.toml) or another line in the report. | 3 |
| `dry_run.py` | Built | A pretend run with a made-up stock: start checks, one message, one planned order, one pretend fill. | Shows that a run is recorded, can be stopped, and restarts safely. NOTHING is sent anywhere. | when you want the pretend run to show another step. | 2 |
| `fill_index_gaps.py` | Built | Fills missing weekday NSE days in the saved NIFTY and India VIX daily files from CSV files the owner downloads by hand from NSE's "Historical Index Data" and "Historical VIX" pages. | One missing VIX day makes volatility "unknown" for about a year of later days, and one missing NIFTY day blocks direction for months. The saved files miss 4 NIFTY and 18 VIX weekdays. | when NSE changes its download columns or date format, or the agreement limit below. | 3 |
| `in_day_check.py` | Built | The live in-day day-nature check. At hourly checkpoints the owner types the real NIFTY 50 value; the tool says WAIT or makes one final call (bullish / bearish / sideways) and saves it. After the day's prices are typed, it scores the calls. Saves to data/live_day_check/in_day_checks.csv. | The 95% test used a 48-share copy of NIFTY; only live days with the real index can show 95%. | the rules are fixed in docs/IN_DAY_CHECK_PLAN.md. A change needs a new RULES_VERSION there and here. | 4 |
| `list_day_types.py` | Built | Lists every 2022-2024 trading day with the market type known BEFORE the market opened (high volatility, bullish, bearish, sideways or unclear), the opening gap known at 9:15, and bullish days that later reversed. Writes docs/DAY_TYPES_2022_2024.md and data/quality_results/day_types_2022_2024.csv. | The owner wants to build strategies one day type at a time, starting with bullish days. | when you want other years. The day type rules are in config/market_conditions.toml. | 4 |
| `live_day_check.py` | Built | Records, before the market opens, what can be said about the day's nature; later scores it against what happened. Prices are typed by the owner. Saves to data/live_day_check/ and writes docs/LIVE_DAY_CHECK_RESULT.md. | A check on days that had not happened when the rules were fixed is the only unseen test of them. | the rules are fixed in docs/LIVE_DAY_CHECK_PLAN.md. A change needs a new RULES_VERSION there and here. | 4 |
| `live_paper_day.py` | Built | Runs a whole market day on PAPER by itself, read-only: 1. checks that finished days are saved (missing ones must be typed: nothing is fetched from NSE, whose terms reportedly forbid automated collection); 2. reads today's NIFTY option contract numbers from Kotak's public F&O contract file (no key); 3. checks the data flow: one Kotak quote each for NIFTY, India VIX and one option; 4. at every in-day checkpoint (10:15 ... 15:15) reads NIFTY from Kotak and runs the in-day check (tools/in_day_check.py) until the day's call is made; each time it logs the live bid and ask of the situation strikes (data/live_day_check/live_quotes.csv: the live slippage evidence); 5. at 15:05 runs the situation check (tools/situation_check.py) with the REAL bid (sold leg) and ask (bought leg) and saves the paper entries; the round-W1 system (tools/paper_portfolio.py) then takes its trades from them within Rs 1.5 lakh; at 15:31 logs the closing quotes; at 15:46 saves today's prices from Kotak's quote (so the next day needs no typing). | The owner wants the system to run like a regular day with real data flowing, and to measure live slippage, instead of typing prices. | INDEX / VIX symbols if Kotak names them differently (the data-flow check shows the reply). | 3 |
| `make_file_guide.py` | Built | Builds docs/FILE_GUIDE.md from the description at the top of every code file. | The guide then cannot slowly become different from the files it describes. | when you want the guide to show something else. To change a file's description, edit that file. | 3 |
| `news_check.py` | Built | Collects headlines (src/abhi_trader/sources/news_feeds.py), then shows the NEWS VIEW: the tone of the relevant headlines first seen since the previous market close, counts of positive / negative / neutral, and the strongest headlines with the words that scored them and their tags. Each view is saved to data/news_live/news_views.csv so it can be scored against the day's real nature later. | The owner wants to see what news the tool takes and whether it works (docs/NEWS_PLAN.md). | TONE_LINE (fixed in the plan before any result; a change needs a note there). | 3 |
| `news_stocks.py` | Built | The news -> stock pipeline. Every step is shown and recorded: STEP 1 NEWS      : stocks with clearly bullish or bearish news since the previous close (headline names matched to the 48 large NIFTY shares by fixed aliases; 2+ headlines, average score +-0.5 or beyond; at most 5 each way, as config/trading_rules.toml says); STEP 2 DAY       : does the news side agree with today's in-day call (bullish / bearish)? STEP 3 SITUATION : is there an attached, tested STOCK situation (a rule card with direction "buy" or "short" that is usable)? Today there is none, so the decision is always WATCH; DECISION         : TRADE only if all three agree; otherwise WATCH (recorded, never traded). With live prices (Live Paper Day) each candidate's price is saved when found and at the close, so the record shows whether "news + day agree" really moved the stock: the evidence a stock situation needs. | Owner (1 Dec 2026): news can suggest stocks, but it is never the final condition; the system must check the situation and trade only if the situation aligns. | ALIASES (names in headlines); MIN_HEADLINES / MIN_SCORE / MAX_EACH (fixed 1 Dec 2026, before results). | 4 |
| `open_dashboard.py` | Built | Starts the screens with password login on this PC and opens them in your browser. | One command to start the dashboard. | when you want another port or start-up step. | 8 |
| `option_price_estimate.py` | Built | Estimates NIFTY put prices during the day (Black-Scholes, volatility = India VIX close x a ratio by distance below NIFTY). The ratio is learned from real end-of-day NIFTY weekly put closes, 2022-2024 only, and the estimate's error against real closes is measured (2022-2024 and, for information, 2025-26). | No intraday option prices are saved; docs/BULLISH_95_PLAN.md needs entry premiums. | BUCKETS; the rate. Re-run after a change and keep the error table. | 5 |
| `paper_portfolio.py` | Built | The PAPER portfolio of the round-W1 system (docs/WORST_MONTH_STUDY.md, docs/ROI_LOOP_RESULT.md): from the situation entries saved today it takes, in the tested order D, F, A, E, B, I, G, H, C, each distinct spread once, while the capital of all open spreads stays within Rs 1.5 lakh. Capital per expiry = the largest loss of all open spreads on that expiry together (put and call spreads offset), summed over expiries. An iron condor (trade F) is taken whole or not at all. Results settle at NIFTY's close on expiry. Writes data/.../portfolio_paper.csv; the page shows ROI on Rs 1.5 lakh. | Owner (2 Dec 2026): add the tested system to the tool and paper trade it. | CAPITAL only with the owner. The portfolio capital rule is an ASSUMPTION until Kotak's margin figures are checked. | 5 |
| `paper_preflight.py` | Built | The check before a paper-trading day (or before a new PC is used). Offline: no key, no internet, no order. Each line is OK, WARN (the day runs, but look at it) or STOP (fix it first): 1. Python and the pinned libraries the live day needs; 2. the round-W1 system: every card the portfolio trades is present, attached and clear; 3. the NSE holiday list covers this year (and next year in December); 4. the saved price history: which finished days the live window will ask you to type; 5. the option price estimate is ready (not the 4-minute learning at 15:05); 6. the data folder can be written, free disk space, the PC does not sleep (Windows); 7. no other Live Paper Day window is running; the paper-trading code is committed in git; 8. the paper account now; with --tests, the paper-trading tests. | The owner wants the tool deployed for paper trading with no stoppers in the day. | PINNED when pyproject.toml changes; PAPER_CODE / PAPER_TESTS when paper-trading files are added. | 5 |
| `run_old_strategies_test.py` | Built | Tests every old same-day strategy version on the saved 2022-2024 download and writes the result. | The old results are checked again independently, with rules and pass marks written first. | when you want the result page to show something else. | 5 |
| `run_orb_test.py` | Built | Runs the approved opening range test on the saved full download and writes the result page. | One place enforces approval, complete data, the record of runs and the locked final period. | when you want the result page to show something else. | 5 |
| `score_day_labels.py` | Built | Scores the day labels given before each day against what the day actually did, 2017-2024: how often right, which real days were missed, what gets confused, and why days are "unclear". Writes docs/DAY_LABEL_SCORECARD.md. | The owner wants to know how much of the day labelling is guessing, what it misses and what is mixed up. | never change a definition below after seeing the result; add a new version and say so. | 4 |
| `segment_days.py` | Built | Puts every 2017-2024 trading day into the segments that saved data can support, using only what was known before the trade day (or at 9:15 for the opening gap). Checks NIFTY's opening price against the NIFTYBEES fund. Writes docs/DAY_SEGMENTS.md and data/quality_results/day_segments_2017_2024.csv. | The owner wants one full picture of what is known about the nature of each past day. | only after changing docs/FACTOR_TEST_PLAN.md, never because of a result. | 4 |
| `situation_check.py` | Built | The situation check, kept apart from the day-nature checks. Each option rule card (direction "sell_put", not removed) describes one SITUATION: the facts that must be true (for example "today's in-day call is bullish, the nearest expiry is within 7 days, the credit after charges is Rs 300+, no spread of this kind is open") and the trade that goes with it. The check reads today's in-day call (made separately with option 6), takes NIFTY / VIX / expiry / option prices, and says which situation fits now, the trade's exact strikes, the credit and the most it can lose, and why the others do not fit. A fitting situation is saved as a PAPER entry (data/live_day_check/option_setups.csv) and settled at expiry from the saved closes. | The owner asked the tool to recognise "this is the situation, so this is the trade", without mixing it into the day-nature check. Paper entries with typed real prices are the live evidence the backtests (estimated prices) could not give. | a new situation = a new card in src/abhi_trader/strategies/approved/ that passed tools/real_price_check.py (evidence.real_price_clear = true); others stay in strategies/not_clear/. Pricing and charges here match tools/bullish_loop.py. | 5 |
| `stop_switch.py` | Built | Lets you see, switch on and switch off the Stop switch from the command window. | A way to stop new entries that works without the dashboard or the database. | when you want another command. | 2 |

## Settings you can change

| File in `config/` | First line of the file |
|---|---|
| `ai_settings.toml` | AI SETTINGS  (approved 28 Nov 2026; provider changed to Google Gemini by the owner on 3 Dec 2026) |
| `authorised_sources.toml` | AUTHORISED SOURCES  (owner's choice, 3 Dec 2026: "official + major press") |
| `capital_allocation.toml` | CAPITAL ALLOCATION  (plan: docs/CAPITAL_ALLOCATION_PLAN.md, 4 Dec 2026) |
| `data_checks.toml` | DATA CHECK LIMITS: when data is too old, missing or strange to trade on |
| `ipo_live.toml` | LIVE IPO SETTINGS  (asked by the owner, 2 Dec 2026) |
| `ipo_sources.toml` | IPO PAGE SOURCES  (owner's decision, 2 Dec 2026) |
| `market_conditions.toml` | MARKET CONDITION RULES: how each day is described |
| `market_holidays.toml` | NSE TRADING HOLIDAYS (weekdays the market is closed), typed by the owner from NSE's published holiday list once a |
| `news_watch.toml` | NEWS WATCH (owner, 4 Dec 2026): how often the server collects headlines by itself, all day and night. |
| `orb_test.toml` | OPENING RANGE BREAKOUT TEST: rules, costs and pass marks, written before any result |
| `risk_limits.toml` | MONEY AND RISK LIMITS  (approved 28 Nov 2026) |
| `sample_download.toml` | SAMPLE DOWNLOAD: which 1-minute history to fetch first and check (used by both sample download tools) |
| `swing_test.toml` | Round 1 (swing) test costs. Rules: docs/SHORT_TERM_TEST_PLAN.md. |
| `trading_rules.toml` | ENTRY, RETRY AND EXIT RULES  (approved 28 Nov 2026) |
| `trading_times.toml` | TRADING TIMES, India time  (approved 28 Nov 2026; the intraday times still need testing) |

## Other folders

| Folder | What it is for |
|---|---|
| `frontend/` | The screens (React and TypeScript). Sample data only |
| `docs/` | Plans, status, findings and guides. Start with `PROJECT_STATUS.md` |
| `tests/unit/` | Checks single rules and calculations |
| `tests/failure_drills/` | Practises Stop, crash, restart and other failures |
| `tests/structure/` | Checks that the project stays organised |
| `tests/security/` | Checks that the history downloader cannot leak the token |
| `tests/replay/` | Not written yet |
| `data/` | Copied data and check results. See `data/DATA_CATALOG.md` |
| `deploy/` | AWS release and recovery steps. Nothing is deployed |
| `runtime/` | Records made while running. Today only pretend runs |
