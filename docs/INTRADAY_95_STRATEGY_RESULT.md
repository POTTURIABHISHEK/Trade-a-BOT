# Trading after the in-day call: result

Made by `tools/intraday_strategy_test.py`; plan `docs/INTRADAY_95_PLAN.md` Part C. NIFTYBEES 15-minute, Rs 60,000 per trade, no leverage, slippage 0.05% each side, Kotak intraday charges. Calls from round C0 move so far; sideways calls not traded. Entry at the call time; exit at target, stop or 15:15.

## Development (Oct 2022-Dec 2024, walk-forward calls), all settings

| Target | Stop | Trades | Won | Net Rs | Worst trade Rs |
|---|---|---|---|---|---|
| 0.3% | 1.0% | 240 | 35% | -18,403 | -704 |
| 0.5% | 0.5% | 240 | 29% | -18,568 | -405 |
| 0.5% | 1.0% | 240 | 30% | -18,667 | -704 |
| 0.5% | none | 240 | 31% | -18,829 | -1,252 |
| 0.3% | none | 240 | 35% | -19,069 | -1,036 |
| 0.3% | 0.5% | 240 | 34% | -19,151 | -405 |
| 0.2% | 1.0% | 240 | 42% | -20,357 | -704 |
| 0.5% | 0.25% | 240 | 27% | -20,391 | -255 |
| 0.2% | none | 240 | 42% | -20,832 | -1,036 |
| 0.2% | 0.5% | 240 | 40% | -21,256 | -405 |
| 0.3% | 0.25% | 240 | 31% | -21,654 | -255 |
| 0.2% | 0.25% | 240 | 36% | -23,316 | -255 |
| 0.1% | 1.0% | 240 | 0% | -23,936 | -704 |
| 0.1% | none | 240 | 0% | -24,411 | -1,036 |
| 0.1% | 0.5% | 240 | 0% | -24,476 | -405 |
| 0.1% | 0.25% | 240 | 0% | -24,915 | -255 |

Settings passing all development checks (90%+ won, profit, 30+ trades): **0**.

## Final, 2025-26 (once)

Chosen: target 0.3%, stop 1.0%. 289 trades, 33% won, net Rs -29,234.

**Pass: NO.**
