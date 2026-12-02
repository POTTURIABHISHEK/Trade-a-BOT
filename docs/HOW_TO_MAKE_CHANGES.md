# How to make changes

## Find the right place
| I want to change... | Open |
|---|---|
| Loss limits, risk per trade, trade counts | `config/risk_limits.toml` |
| Report time, entry cut-off, closing time | `config/trading_times.toml` |
| Retry, order type, exit switches, stock lists | `config/trading_rules.toml` |
| AI model, time limit, daily requests | `config/ai_settings.toml` |
| How old or strange data may be (proposed numbers) | `config/data_checks.toml` |
| Which sample stocks and dates are downloaded | `config/sample_download.toml` |
| How a day is called bullish, sideways, volatile and so on (proposed numbers) | `config/market_conditions.toml` |
| Anything else | `docs/FILE_GUIDE.md`, column "Change it when you want to" |

## Steps for any change
1. Write what you want to change and why.
2. Change one thing at a time.
3. If it changes behaviour, test it before paper use, and paper before real use.
4. Update `docs/ARCHITECTURE.md` if a decision changed. Settings and the architecture must agree.
   After editing code or file descriptions, run `python -I tools/make_file_guide.py`.
5. Add one line to the change log below.

**Today** the settings are read and checked, but no trading code acts on them. After editing, run `python -m pytest -q`. A wrong or contradicting value makes loading fail. The tests also hold the approved main limits, so a deliberate limit change needs the matching test updated.

**Never** put passwords, API keys, login codes or account numbers in any file here. One exception, asked for by the owner: the dashboard password in `.env`, which Git is told to ignore.

## Change log
| Date | What changed | Why |
|---|---|---|
| 29 Nov 2026 | History loading uses far less memory: candles wait as plain numbers and one day is rebuilt at a time. No price or rule changed | The data scan filled the PC's memory and almost stopped |
| 29 Nov 2026 | Dashboard redesigned: one dark theme, side menu, overview tiles, 3D background, rebuilt 3D system view, Inter font | Owner found the first design unprofessional |
| 29 Nov 2026 | Dashboard: password login checked by Python (`.env`), real Stop switch, System screen, logo, movement with an off switch, 3D agents page (`three` 0.187.0) | Owner asked for it |
| 29 Nov 2026 | Late time stamps: such days move back one minute (choice A) and are listed in the result | Owner approved the recommended choice, before any result |
| 29 Nov 2026 | Four sample screens in React with TypeScript | Owner approved React |
| 29 Nov 2026 | Rule matching, limits, sizing, suggestions, exit rules, pretend broker, order drills; market blocking matches the approved design | Owner asked to build the rest while the download runs |
| 29 Nov 2026 | Owner approved the data-handling rules added while building | Needed before any result |
| 29 Nov 2026 | 9:15 rule A, full resumable download, January check, loading, approval block, run record, result page | Owner approved the test plan |
| 29 Nov 2026 | Kotak 1-minute sample downloader with a history-depth check; tested with made-up replies | Owner has only a Kotak account and asked for it |
| 29 Nov 2026 | Opening range test engine, costs, pass marks and `ORB_TEST_PLAN.md` (proposed); tested with made-up prices | Owner chose Upstox and asked to test this idea first |
| 29 Nov 2026 | Upstox 1-minute sample downloader and checks, tested with made-up replies | Owner asked for it after the data options check |
| 29 Nov 2026 | Design: strategies are now condition-based rules (documents only) | Owner approved: a day label alone is too broad to take a trade |
| 28 Nov 2026 | Stage 4: indicators, market condition rules, history report; delivery set to suggestions only | Owner chose suggestions first and approved stage 4 |
| 28 Nov 2026 | Stage 3 part: saved-data readers, data gate, quality report, status page, generated file guide | Approved start of stage 3; keep the project organised |
| 28 Nov 2026 | Stage 2 foundation built: settings checks, journal, positions, Stop switch, safe start, tests | Approved start of stage 2 |
| 28 Nov 2026 | Project folders, described placeholder files, settings and data copy created | Start of the new project |
