# backtesting

Tests strategies on past data.

| File | What it does |
|---|---|
| `run_backtest.py` | Runs the same decision code on past data |
| `trading_costs.py` | Calculates charges, slippage and delay |
| `unused_data_test.py` | Tests a strategy on data not used to design it |
| `test_settings.py` | Reads and checks `config/orb_test.toml` |
| `prepare_test_days.py` | Chooses each past day's stocks using only earlier days |
| `load_history.py` | Reads the saved full download month by month |
| `test_record.py` | Records every run; enforces approval and the locked final period |

Plan and pass marks: `docs/ORB_TEST_PLAN.md`. Run with `python -I tools/run_orb_test.py` after the full download. Tested with made-up data only.
