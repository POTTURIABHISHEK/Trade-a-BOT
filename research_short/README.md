# Round 1: swing research

Plans: `docs/SHORT_TERM_TEST_PLAN.md` and `docs/TARGET_SEARCH_PLAN.md`. Research only; no order code.

| File | What it does |
|---|---|
| `check_daily_data.py` | Checks the NSE daily files (already run) |
| `corporate_actions.py` | Reads the company-action record |
| `load_daily_prices.py` | Price histories, adjustment, share list, market filter |
| `swing_rules.py` | The six versions |
| `swing_portfolio.py` | Day-by-day money rules, costs and trades |
| `swing_report.py` | Target marks and result tables |
| `run_swing_test.py` | Runs the round once. `--check` only lists what is still missing |
