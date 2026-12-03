# ABHI AI Trader: Architecture (version 2, 28 Nov 2026)

**Status: a plan. The folders, described placeholder files, settings and a data copy exist; the stage 2 foundation and part of stage 3 (saved-data readers and data gate) are built and tested on this PC (see `PROJECT_STATUS.md`); no broker or live data is connected. The decision path and order drills were added on 29 Nov with a pretend broker only (see `PROJECT_STATUS.md`).** The owner approved the design summary on 28 Nov 2026. The owner also approved, on 28 Nov 2026, the details first marked **(proposed)**; the label is kept to show which were added while writing. This is a new project, separate from Abhi-Trading and Abhi-Trading-v2.

**Added 30 Nov 2026:** five market sections (intraday, F&O, short term, long term, IPO) were approved. They are described in `MARKET_SECTIONS_PLAN.md`, which this document does not yet cover in detail.

## 1. What it is

A private tool, used only by its owner, that analyses, decides, places trades and monitors them automatically. It combines **news + market data + technical analysis**.

| Item | Decision |
|---|---|
| Hosting | AWS Mumbai: server and storage. Supabase is not used |
| Broker | Kotak |
| AI at run time | Google Gemini only (owner, 3 Dec 2026; OpenAI removed), through an API key, for news and complex decisions, only on a high-impact trigger and only from authorised sources. It can block a new entry, never make one. Claude is used for coding and upgrades, not inside the tool |
| Control | Phone-friendly private dashboard with authenticator login |
| Capital | Rs 60,000, shared; no borrowed buying power at first |
| First segments | Intraday stocks (buy and short), then index option buying. Others later |
| Entry chart | 5-minute (to be tested), with live prices watched for protection |

Aim: good trades with controlled loss. No design can promise profit or a maximum loss.

## 2. Core rules

1. **Code calculates and fixed rules decide. AI analyses news.** AI cannot create a trade, raise a size or change a limit.
2. **Only approved condition rules trade** (section 7). No complete match means no new trade. Keeping cash is a valid decision.
3. **Unclear means no new trade.** If a safety fact is missing, old or conflicting, all new entries are blocked. If a fact that one rule needs is unclear, that rule cannot trade.
4. **Exits and protection come first.** They never wait for AI, news, the database copy or a report.
5. **No unproven confidence.** Confidence comes from past test and paper results, with the number of similar trades shown.
6. **The same decision code runs in testing, paper and real trading.**
7. **Every decision is recorded** with exactly what was known at that moment.
8. **No rule changes itself.** Every change is tested and approved by the owner.

## 3. Big picture

```
                MASTER ORCHESTRATOR  (schedule, time limits, order of steps)
                                      |
 SOURCES                              v
 Kotak live prices ---> Source      Data Quality ---> Technical Analyst ---+
 Market history          connectors     (gate)   ---> Market Condition ----+--> Strategy
 Global markets, VIX                                                       |      |
 Filings, events, news --> News Watch --> Trigger --> News Analyst (AI) ---+      v
                                                                        Risk Manager
                                                                             |
                                                                     Execution --> Kotak
                                                                             |    (or simulator)
                          Position Guard <--- live prices ---> open trades --+
                                      |
                          Portfolio and Journal ---> Reports, alerts, evaluation

 OUTSIDE THE SERVER:  Outside Monitor (alerts if the server goes silent)
 MANUAL BACKUP:       Kotak's own app or website
```

## 4. Agents

An agent is a part with one job, a fixed input and a fixed output. Only the News Analyst and the after-hours Research Assistant use AI.

| Agent | Job | AI | If it fails |
|---|---|---|---|
| **Master Orchestrator** | Runs steps in order, enforces deadlines | No | No new entries; Outside Monitor alerts |
| **Market Data** | Live prices, history, global markets, VIX, filings, events | No | Block affected entries |
| **Data Quality** | Rejects old, missing, repeated, impossible or disagreeing data | No | Block entries |
| **Technical Analyst** | Trend, momentum, levels, volume, volatility, liquidity | No | Block entries |
| **Market Condition** | Supplies facts about the day (section 6) | No | Rules needing an unknown fact cannot match; unknown stress blocks all entries |
| **News Watch** | Collects news continuously, removes repeats, checks source | No | News "unknown": block entries that need it |
| **News Analyst** | Deep analysis when a trigger is met | Yes | Block entries that need it |
| **Strategy** | Matches approved condition rules, ranks candidates | No | No proposals |
| **Risk Manager** | Sizes, approves or rejects; final say on entries | No | Reject all entries |
| **Execution** | Sends, tracks, changes and cancels orders | No | Stop entries; reconcile |
| **Position Guard** | Watches open trades; runs stop, exit and warning rules | No | Alert at once; broker-held stop and manual backup |
| **Portfolio and Journal** | Money, positions, orders, reasons | No | Stop entries |
| **Reporter** | Morning report, alerts, end-of-day email | No | Trading rules unaffected; retry and show on dashboard |
| **Evaluation** | Compares tests, paper and real results | No | Trading rules unaffected |
| **Research Assistant** (later) | After hours: studies difficult cases, suggests changes | Yes | No effect on trading |

## 5. A trading day

| When | What happens |
|---|---|
| Before market | Log in to Kotak, compare our records with the broker, check data, limits and server health |
| 8:30 AM | Morning report: Fed, RBI and other events, authentic news, up to 5 positive and 5 negative stocks from Nifty 200 (or none), early market view |
| After opening | Update the market condition with the opening gap and live movement |
| During market | Watch, trigger, decide, execute, protect |
| 2:45 PM (to be tested) | No new intraday entries |
| 3:10 PM (to be tested) | Begin closing remaining intraday trades. Earlier if the broker or session requires it |
| After close | Confirm with the broker that nothing unintended is open, reconcile, send the end-of-day email, back up |

### News that counts as authentic
- An official exchange, company or regulator source, **or** two independent reliable reports. **(proposed:** copies of the same report count as one.)
- A rumour never causes a trade.
- No news is a "sure shot". The price may move the other way.

## 6. Market condition

| Factor | Values |
|---|---|
| Direction | Bullish, bearish, sideways, unclear |
| Volatility | Calm, normal, high, extreme |
| Opening | Gap up, gap down, flat |
| Movement | Trending, range-bound, choppy, reversing, breaking out |
| Events | Normal, Fed or RBI day, budget, election results, company results, options expiry |
| Participation | Broad, or driven by few stocks |
| Stress | Normal, sudden crash or spike, low liquidity, trading halt |

Inputs: India VIX, GIFT Nifty, US and Asian markets, crude oil, dollar-rupee, institutional buying and selling, market breadth, where a permitted source exists. Some are only daily and must be used with their true publication time.

These factors are **facts that condition rules may use**. A day label such as bullish or sideways never creates a trade by itself. A rule for a sideways market needs its own approval. Extreme stress blocks entries; open trades follow their risk rules. Each value needs a measurable definition before testing. More conditions can be added. A strategy need not exist for every combination: some factors only reduce size or block.

## 7. Strategies: condition-based rules
**Approved by the owner on 29 Nov 2026.** The tool does not choose a strategy from a day label alone. Each strategy is a **condition rule**:

> **If these conditions are met, use this method: buy or short, with this entry, stop and exit.**

**"Finding the gap"** means finding an entry where an approved rule has room to gain.

### How a decision is made
1. **Safety checks, for all rules:** broker or account state as far as the current phase knows it, Stop, loss limits, usable data, stress and trading halt, and the event calendar. A failed or unknown safety check means no new trade.
2. **Read the facts** each rule needs: stock volume and price movement, opening gap, key levels, market facts, news and so on, using only what was known at that moment.
3. **Match:** every required condition of a rule must be true. A condition is true, false or **unknown**. Unknown never counts as true. If a "do not trade if" condition cannot be checked, that rule does not match.
4. **Several matches:** buy and short for the same stock means no trade for that stock. Two rules in the same direction make **one** trade, using the entry, stop and exit of the higher-ranked rule; size is not added. Ranking uses the order fixed by test results in advance.
5. **Risk Manager:** size, costs, money and limits (sections 8 and 9).
6. **Result:** a suggestion that names the rule, its version and the conditions that passed; otherwise "No trade". Automatic orders, if approved later, use the same rules.

### What each rule card states
| Part | Contents |
|---|---|
| Identity | Name, version, status, source |
| Direction | Buy or short (separate rules, tested separately) |
| Required conditions | For each: the fact, the comparison, the number, where the data comes from, when it is known |
| Do not trade if | Blocking conditions |
| Time | When the rule may be used, and when a suggestion expires |
| Trade plan | Entry trigger, maximum entry distance, stop, target or trailing method, time limit, warning signs |
| Expectations | Delay and slippage assumed |
| Evidence | Test results, number of versions tried, approval record |

### Guarding against luck
- Start with a few conditions that each have a stated reason. More combinations mean fewer examples of each.
- A condition is added only if it helps on the development period. Every version tried is counted. The final test period is not used to choose conditions.
- A rule needs enough trades to be judged. The numbers are fixed before testing.
- **No rule is created, changed or loosened during trading.** AI may supply a news fact; it never writes a rule. New situations are studied after hours, then tested and approved.

**Sources:** the owner's ideas and public research. Copied code or paid material needs permission to use it.

**Life of a rule:** idea → written rule card → past test → test on unused data → paper → owner approval → small real trades → full limits. A rule can be paused or removed at any stage.

**Testing hundreds of ideas will make some look good by luck.** So we record every version tried and keep a fresh test period.

### Entry checks
**Stage 1, all must pass:** enough similar past trades; profit after charges and realistic prices; success on unused data; worst-case risk within limits; fresh and complete data; enough liquidity; enough capital; defined entry, exit and stop; no conflict with news or open positions.

**Stage 2, rank the passes:** expected gain against risk, measured confidence, signal agreement, recent paper or real results. A high rank cannot override a failed check.

**Confidence:** High, Medium, Low, Unproven. Only High and Medium may trade with real money. The numbers defining them are fixed before testing.

## 8. When signals conflict

Checked in this order. Signals are not averaged.

1. Are actual orders and positions at the broker known? If not, check before sending more.
2. Do open trades have stop and exit protection?
3. Are the stop button and loss limits clear?
4. Is essential data fresh and consistent?
5. Is there confirmed dangerous news?
6. Does an approved condition rule match completely?
7. Is the expected gain worth the risk after costs?
8. Which passing trade ranks highest?

A failed entry check never stops necessary protection.

## 9. Money and risk

| Limit | Value |
|---|---|
| Risk per trade, High confidence | up to Rs 300 |
| Risk per trade, Medium confidence | up to Rs 150 |
| Low or Unproven | no real trade |
| Daily loss: stop new trades | Rs 900 |
| Fall from highest account value: pause for owner's review | Rs 6,000 |
| Open positions | up to 2 |
| New trades per day | up to 3 |
| After 2 losing trades | only one more, High confidence, within all limits |
| Per sector | one position |
| Total position value | not more than available cash |

The tool may use less than these limits, never more. Real losses can exceed them because of price jumps, slippage, unfilled orders or outages.

**(proposed) Daily room left** = Rs 900 − today's net realised loss after charges − risk still open. For each open trade use the larger of its planned risk and its current loss. A day's profit does not raise the room above Rs 900.

### Trade size
**Quantity = (allowed risk − fixed costs) ÷ (stop distance + per-share costs and slippage)**, rounded down. Allowed risk is the smaller of the confidence limit and the daily room left.

Then take the **smallest** of: that quantity, what cash allows, the per-stock cap, and what liquidity allows. If it is zero, or one options lot exceeds the risk, skip.

Example with made-up costs: buy Rs 500, stop Rs 494, risk Rs 300, slippage Rs 0.50 a share, charges Rs 40: (300 − 40) ÷ 6.50 = **40 shares**. Real charges change with trade size, so the code recalculates them for the final quantity.

- Exact decimal arithmetic for money; correct price steps and lot sizes.
- Recalculate just before ordering.
- The Risk Manager checks size and limits separately from the code that proposed them.
- A trade whose charges are too large for its expected gain is skipped.
- Priority goes to higher-ranked trades. **(proposed)** The per-stock cap is fixed during strategy testing.

**Options:** lot sizes are fixed, so many setups may not fit Rs 60,000. A stop is never tightened just to make a lot fit. In the earlier test, option selling needed about Rs 1.95 lakh for one lot. Futures are likely too large; current margins were not checked.

## 10. Entries

- **Near-entry trigger:** as a stock approaches an approved entry, fetch the latest news and call AI if analysis is needed. At entry, check for newer news and recheck price, size and risk.
- **Limit orders** by default. Not filled in time: cancel the unfilled part.
- **Urgent entry:** a price-capped order, only for a tested setup. It may fill partly or not at all.
- **Missed entry:** skip. One retry is allowed only if the situation supports it and **all** pass:
  1. Highest tested confidence, with enough similar trades.
  2. Setup still valid and within the maximum entry distance.
  3. Fresh news and data check passes.
  4. Expected gain after costs still meets the minimum at the new price.
  5. Quantity recalculated, stop kept at its logical level.
  6. All loss, position and trade limits pass.
  7. No better qualifying trade exists.
- Before a retry, confirm the first order's state and cancel what is unfilled. Count shares already bought.
- Unused cash is never a reason to trade. Retries are tested separately.

## 11. Open trades and exits

- Before entry, set stop, target or trailing method, time limit and warning signs. Each strategy uses its own tested exit method.
- Place the stop with the broker as soon as shares are bought or sold short. If it is rejected: alert and try to close safely.
- A stop moves only to reduce risk or protect profit. It never allows more loss.
- Close when the tested time limit passes, or when the original reason is no longer valid.
- No re-entry in the same stock that day after a stop-loss.
- A profitable day does not force trading to stop.
- Urgent exits need a tested retry rule if the first price-capped order does not fill.

**One exit, never two:** before an early exit, safely handle the existing stop order, by changing it or by cancelling and confirming it, depending on what Kotak supports. Avoid both filling, which could open an opposite trade. Also avoid a long gap with no protection. Partly filled orders are protected for the filled quantity at once.

### Three safeguards, plus the stop
1. **Price watch:** flickering, sharp or erratic moves, unusual volume, disappearing buyers or sellers. Definitions to be set and tested.
2. **News check:** an immediate search of the news sources over HTTPS.
3. **Quick AI analysis:** is it reliable, high impact, and against **this** trade? For a short, good news may be the danger.

**Backup:** the broker-held stop. It cannot guarantee the exit price or a fill.

| Situation | Action |
|---|---|
| Stop triggered | Exit starts without waiting |
| Reliable high-impact news against the trade, and price confirms | Close |
| News against the trade, price not confirming | Alert and watch closely |
| New opportunity from news during market hours | Allowed only after price confirms and every check passes |
| Rumour or no news found | Price warning and stop rules; unseen news may still exist |
| AI or news slow or down | Do not wait; follow price rules; block entries needing it |
| Slowly sliding into loss | Warn at half the planned loss; check progress, time limit, market and sector |
| Sudden move in favour | Strategy's profit-protection and exit rules |
| Sudden move against | Stop and exit rules at once; news check alongside |
| Possible big-player activity supports the trade | Hold if rules still pass; add no money automatically |
| It goes against the trade | Reassess; reduce, tighten or exit by tested rules |

Big players usually cannot be identified live. Volume, large trades, waiting orders and open-interest changes are only clues. Waiting orders can disappear, and named large-deal reports may arrive too late.

### Other complex cases
| Case | Action |
|---|---|
| Strong chart, dangerous news | No new trade |
| Good news, falling price | Do not buy |
| Two good stocks in one sector | Only the higher ranked |
| Broker does not reply | Check order status before sending again |
| Price moved away before entry | Skip, or use the retry rule |
| Data sources disagree | No new trade |
| Server restarts | Compare records with the broker before acting |
| Unknown situation | Block entries, protect open trades, alert |

## 12. AI design

**Triggers only:** near entry; important news about a holding; unusual price or volume; major market event; owner's request. The 8:30 report uses it only for items that need analysis.

**Input:** collected news text with source and time, the stock name, and the minimum price context. **(proposed)** No keys, login details, account numbers or balances.

**Output, in a fixed format checked by code:** what happened; affected stocks; for and against; positive, negative or unclear; impact level; confirmed and unconfirmed points; source references and times; what is missing.

**Guardrails**
- News text is untrusted: it may contain text meant to steer the AI. The AI gets no order, account or settings tools.
- A cited source must be one that was supplied. Refused, cut-off or badly formed answers count as no answer.
- **Deadline 20 seconds**, including any retry. Exits never wait.
- **No backup AI.** If Gemini fails, nothing is vetoed: the tested price rules decide (Gemini only ever blocks, so no entry needs it).
- **Authorised sources only** (`config/authorised_sources.toml`): a cited page must be on the list and must have been read by Google Search; authentic = one official source or two different press outlets, decided by code.
- **Veto only (owner, 3 Dec 2026):** an authentic, high-impact event against a new entry blocks it (F&O paper trades, long-term buys). Gemini never creates, enlarges or keeps a trade.
- Reuse a recent answer only if no newer news arrived.

**Volume and cost:** about 20 requests a day or fewer is expected. **(proposed)** Warn at 20; stop at 50 to catch a runaway loop; keep priority for open positions. Set a spending limit in the Google AI Studio / Cloud billing account too. No monthly money limit has been fixed, and cost is not yet estimated.

**Model:** `gemini-3.5-flash-lite` (owner, 3 Dec 2026), with Google Search grounding. Gemini API use is billed by Google.

**After hours:** the Research Assistant may study difficult cases and suggest solutions. A suggestion becomes a rule only after testing and the owner's approval.

## 13. Speed

- Prepare stocks, levels, news and limits before the market opens.
- Use a live price feed, if Kotak's access supports what is needed.
- Keep the server and program running; run independent checks together.
- Price watching runs apart from news and AI work, so a slow call cannot block it.
- Record urgent actions on the server first. Copy to backup storage later.
- Old signals expire.

| Step | Target to test, not a promise |
|---|---|
| Price update received → decision | under 1 second |
| Decision → order sent | under 1 second |
| Triggered news and AI check | up to 20 seconds |

Measure every delay, including broker replies and fills. Past tests and paper trading include delay and slippage. The strategies must not depend on beating high-speed firms by milliseconds.

## 14. Crash safety

| Risk | Protection |
|---|---|
| Duplicate order | Our own ID for each intent; write the plan before sending; if the reply is lost, ask the broker before any resend |
| Two copies running | A single-instance lock; only one part may send orders |
| Restart | Load journal → read broker orders and positions → fix differences → confirm stops → only then allow entries |
| Records disagree with broker | Treat the broker as the fact, alert, block entries until resolved |
| Program stuck | Heartbeats, time limits, automatic restart with the same safe start |
| Server down | Outside Monitor alerts; owner uses Kotak directly |
| Disk or data loss | Backups to Amazon S3, with a **tested** restore |
| Wrong clock | Time sync check; block entries if wrong |
| Runaway loop | Limits on orders per minute and per day, enforced next to the order sender |

**Order states:** planned → sending → accepted → partly filled → filled, or rejected, cancelled, **unknown**. "Unknown" blocks related new orders until the broker is checked.

**Buttons**
- **Stop:** no new entries, cancel unfilled entry orders, keep stop protection.
- **Close all:** separate, with confirmation.

If the broker or network is unreachable, the tool may be unable to change or close trades.

## 15. Alerts and reports

- **Urgent:** Telegram and email, for order failures, missing stops, loss limits, disconnections, dangerous news and server silence.
- **Morning:** section 5.
- **End of day:** trades and reasons; profit or loss after charges (estimated until final); open positions; missed and rejected trades; news and AI use; delays; errors.

## 16. Hosting and security

- AWS Mumbai, one always-running server. The owner has chosen a "large" size; exact type, sufficiency and cost are unchecked.
- PostgreSQL on that server; backups and raw files in Amazon S3. A managed database is a later option.
- Fixed public IP address for broker access, if required (to verify).
- HTTPS only; dashboard login with authenticator code; login attempt limits; database and server admin not open to the internet.
- Keys in AWS secret storage **(proposed)**, never in code, the browser, logs, email or chat.
- Separate development (this PC), paper and real settings. A development copy cannot send real orders.
- Releases: source control, tests pass, one-step deploy and rollback. **(proposed)** No release during market hours.
- Outside Monitor runs off the server, for example an AWS alarm or an uptime service.

### Sources
Each source has its own connector and a written record: permitted use, update rate, maximum age, trust level, backup source and true publication time. Anything sent to us from outside needs sender checks, size and rate limits and repeat protection, and can never place a trade directly.

## 17. Testing

| Test | Purpose |
|---|---|
| Unit tests | Every calculation and limit, including edge cases |
| Past-data tests | Each market condition with enough examples; charges, slippage, delay; no future information |
| Unused-data test | Fresh period not used to design the rules |
| Replay | Recorded days through the live decision code |
| Failure drills | Price jumps, frozen or stale data, AI outage, broker timeout, rejected stop, partial fill, both exits filling, restart, disk full |
| Security | Login, secrets, manipulated news text, repeated inbound messages |
| Paper | Live data, simulated orders |

**Not every possibility can be tested.** A condition with too few examples gets no real trade. AI judgments on old news may use later knowledge, so news rules need forward paper evidence. A simulator cannot show real queue position or fills, which is why a small real stage follows paper.

## 18. Old data

Useful data is now copied into `data/` with clearer folder names. See `data/DATA_CATALOG.md` for locations, sizes and trust levels. Four sector index files (commodities, financial, media, services) have one row or none and are not usable. No 5-minute price file was found among the copies. The table below uses the **old** names.

| Old data | Use |
|---|---|
| `market_data/bhav` (NSE daily files, 2016 to 27 Nov 2026) | Take: daily history, includes delisted stocks |
| `market_data/daily_index`, India VIX | Take: market condition. VIX 15-minute only from 29 Jul 2026 |
| `fo` end-of-day options files | Take for daily research. **Not enough for intraday options tests** |
| `output/live` recorded quotes (14 market days, 4 clean) | Take: replay tests |
| `output/news/headlines.csv` (6 to 28 Nov, titles only) | Take: format and AI tests, not proof of profit |
| 15-minute files | Research only: of 489 watched stocks, 243 had none |
| `60m`, `daily`, `daily_all`, `daily_etf`, `deep` | Check source, adjustments and overlap first |
| Old reports and paper records | Reference |
| `.env`, keys, cookies, caches, logs | Never copy |

Copy, do not move. **The biggest gap: no 5-minute history was found in the copied price files** (checked from the latest rows of each), which the 5-minute entry test needs. The data budget is **Rs 500 a month**, used only if required; whether that buys enough intraday or options history has not been checked. If free and permitted sources are not enough, testing is limited or must wait.

Earlier tests showed no reliable advantage in the old intraday strategies. **No strategy is ready for real money.**

## 19. Folder layout

Names say what things do. No `v2`, `new`, `final` or short codes.

```
Abhi-AI-Trader/
  docs/                 ARCHITECTURE.md, FILE_GUIDE.md, HOW_TO_MAKE_CHANGES.md,
                        STAGE_1_FINDINGS.md, STRATEGY_CANDIDATES.md
  config/               risk_limits, trading_times, trading_rules, ai_settings,
                        data_checks, market_conditions
  src/abhi_trader/
    orchestrator/       trading_day.py, schedule.py, stop_control.py,
                        single_instance.py, safe_start.py
    sources/            kotak_prices.py, market_history.py, global_markets.py,
                        exchange_filings.py, news_feeds.py
    data_quality/       check_data.py
    analysis/           calculate_indicators.py, detect_market_condition.py
    news/               watch_news.py, check_authenticity.py, news_triggers.py,
                        analyse_news.py
    ai/                 gemini_gateway.py, answer_formats.py, prompts/
    strategies/         strategy_registry.py, match_and_rank.py, approved/
    risk/               calculate_trade_size.py, check_limits.py, confidence_levels.py
    execution/          order_manager.py, kotak_orders.py, simulated_broker.py,
                        reconcile_with_broker.py
    position_guard/     watch_open_trades.py, price_warnings.py, exit_rules.py
    portfolio/          journal.py, positions.py
    reports/            morning_report.py, urgent_alerts.py, end_of_day_email.py
    evaluation/         performance_report.py
    research/           research_assistant.py
    dashboard/          web_app.py, login.py, controls.py, pages/
    shared/             message_formats.py, database.py, clock.py, money.py, settings.py
  backtesting/          run_backtest.py, trading_costs.py, unused_data_test.py
  monitor/              outside_monitor/
  deploy/               environments, release, rollback, backup, restore
  tests/                unit/, replay/, failure_drills/, security/, structure/
  tools/                copy_old_data.py, dry_run.py, stop_switch.py,
                        check_all_data.py, make_file_guide.py, describe_saved_days.py
  data/                 never committed (only DATA_CATALOG.md may be)
```

Technology **(proposed):** Python, FastAPI, PostgreSQL, typed message checks (Pydantic). For the dashboard (approved by the owner 29 Nov): React with TypeScript, in `frontend/`. Rules and money calculations stay in Python. No heavy agent framework: the steps are fixed.

**Every message between agents carries:** run ID, agent and version, data time, creation time, expiry, input references, status (`OK`, `DEGRADED`, `FAILED`), result and reasons. Failed or expired messages are refused. `DEGRADED` cannot approve an entry.

## 20. Build order

One stage at a time. The next starts only after the current one passes and the owner agrees.

| Stage | Build | Done when |
|---|---|---|
| 1 | **Check blockers** (research, little code): intraday and options data; Kotak login, live feed, order types, stops, fixed IP; SEBI and exchange rules; news source terms | A written findings report; gaps have a decision |
| 2 | Skeleton, message formats, journal, settings, stop control | A dummy run records, stops and restarts safely |
| 3 | Source connectors, data quality, old data copy | Old, missing and bad data are blocked in tests |
| 4 | Technical analysis and market condition | Same input, same output; no future data |
| 5 | Backtester, then strategy research | Costs and delay included; unused-data results reported honestly, including "no strategy passed" |
| 6 | Risk, sizing, order manager, position guard, simulated broker | Limit, duplicate, partial-fill, double-exit and restart drills pass |
| 7 | News watch, triggers, Gemini analyst | Fixed format, 20-second limit, outage and manipulation tests pass |
| 8 | Orchestrator, dashboard, alerts, reports | A full replay day runs unattended on this PC |
| 9 | AWS deployment, outside monitor, **paper trading** | Security, restore, rollback and stop drills pass; paper meets targets set beforehand |
| 10 | **Small real trades** | Broker and rule checks verified; owner's written approval |
| 11 | Full limits | Small-stage results meet targets; owner approves |
| 12 | Index option buying, through the same stages | Needs suitable intraday options data |

Real-order sending is not built into a usable state before stage 6 testing, and stays switched off until stage 10 approval. Testing the broker in stage 1 sends no orders without separate approval.

## 21. Still to settle

**Change approved 28 Nov 2026: suggestions first.** Until a later approval, the tool only suggests trades and the owner places them. Each suggestion shows stock, buy or short, entry price limit, stop-loss, target or exit rule, quantity, tested confidence, reason and expiry; otherwise "No trade". Where sections above describe sending, changing or protecting broker orders, that is the later automatic phase. In the first phase a stop is only a suggested level: the owner must place and manage it at the broker, and the tool does not know what was really placed unless told. Stage 6 builds sizing, suggestions and a pretend broker; stage 10 means small real trades placed by the owner.

**Stage 4:** built. Market rule numbers in `config/market_conditions.toml` are proposed. Added while building: a move made mostly in one day is not yet a trend, and a day that keeps crossing its opening price is not a reversal.

**Stage 2:** built. The development journal uses SQLite because no PostgreSQL was available; the PostgreSQL path is written but never run, and must pass the journal tests before server use.

**Stage 1 findings so far are in `STAGE_1_FINDINGS.md`.** Most important: fixed-IP order access is reportedly limited to "tech-savvy" retail investors, so real orders depend on Kotak confirming eligibility. Kotak states market orders are not allowed for retail algos, and its current SDK does not support bracket or cover orders.

| Item | When |
|---|---|
| Current SEBI, exchange and Kotak automation rules. Not verified from official sources, including market-order, fixed-IP and algorithm tagging requirements | Stage 1 |
| 5-minute and options history within Rs 500 a month | Stage 1 |
| News, global market and filing sources and their terms | Stage 1 |
| Exact AWS server type and monthly cost | Before stage 9 |
| Market condition definitions | Stage 4 |
| Confidence levels, approval numbers, per-stock cap, flickering and warning definitions | Before testing in stage 5 |
| Gemini cost and money limit (model chosen: gemini-3.5-flash-lite) | Stage 7 |
| Paper and small-trade pass targets | Before stage 9 |
