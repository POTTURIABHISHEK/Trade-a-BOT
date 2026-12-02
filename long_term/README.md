# Long term

Rules: `docs/LONG_TERM_PLAN.md`; deciding factors: `docs/LONG_TERM_FACTORS_PLAN.md`. Information only: no score, rank or suggestion. Start with
**Build Long Term Facts.bat**, then **Open Dashboard.bat** and choose Long term.

| File | What it does |
|---|---|
| `build_long_term_facts.py` | Reads every saved NSE daily file and the company-action record; writes `data/long_term/` and `docs/LONG_TERM_DATA_CHECK.md` |
| `company_facts.py` | The figures for one share: returns beside NIFTY, year by year, largest fall, price swing, traded value, chart |
| `dividend_record.py` | Reads dividends from NSE's company-action files |
| `technical_factors.py` | 8 price factors (trend, strength against NIFTY, distance from high, swing, fall, traded value, restrictions) |
| `fundamental_factors.py` | 10 results and ownership factors, read from `data/long_term/fundamentals/` (no source chosen yet) |
| `call_factors.py` | Tone and guidance from saved call and meeting transcripts in `data/long_term/calls/<SYMBOL>/` |
| `news_factors.py` | News tone and serious-event warnings from the saved headlines |
| `factor_card.py` | Puts the factors together for the share page; holds the draft rule (no verdict shown) |
| `backtest_factors.py` | Quarterly portfolio backtest of the price factors (`Backtest Long Term Factors.bat`, `docs/LONG_TERM_BACKTEST.md`) |
| `strategy_search.py` | Monthly backtest of concentrated strategies (momentum, trend filter, low volatility) and a walk-forward choice against NIFTY (`Long Term Strategy Search.bat`, `docs/LONG_TERM_STRATEGIES.md`) |
| `target_loop.py` | Loop over exits and picking to chase 90% win rate and 60% a year; chosen on 2018-2022, checked once on 2023-2026 (`docs/LONG_TERM_TARGET_LOOP.md`) |
| `paper_long_term.py` | PAPER trading of the chosen strategy (momentum top 10, skip swing over 60%, 6-month hold) from the 30 Nov 2026 month-end on Rs 1 lakh; append-only record (`Long Term Paper Trading.bat`, `data/long_term/paper/PAPER_REPORT.md`) |
| `loss_study.py` | Why the best setting's trades lost, which winners it missed, and fixes chosen on 2018-2022 and checked once on 2023-2026 (`docs/LONG_TERM_LOSS_STUDY.md`) |
| `test_technical_factors.py` | Tests the price factors on 2017-2024 (`Test Long Term Factors.bat`, `docs/LONG_TERM_FACTORS_TEST.md`) |

Prices are adjusted with `research_short/load_daily_prices.py` and `research_short/corporate_actions.py`.
A figure that crosses a price break we cannot explain is written as not known.

**Saving results or transcripts by hand:** results go in `data/long_term/fundamentals/<SYMBOL>_years.csv` and
`<SYMBOL>_holding.csv` (columns in `LONG_TERM_FACTORS_PLAN.md` section 3); a call transcript goes in
`data/long_term/calls/<SYMBOL>/<YYYY-MM-DD>.txt` or `.pdf`. Then run Build Long Term Facts again.
