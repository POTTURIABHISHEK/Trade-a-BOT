# Pre-open call strategies: 90% win rate and profit, result

Made by `tools/preopen_strategy_test.py`; plan `docs/PREOPEN_90_PLAN.md` Part B. NIFTYBEES 15-minute, Rs 60,000 per trade, no leverage, Kotak intraday charges from `config/orb_test.toml`. Direction = the pre-open call (round R1); sideways calls are not traded. Entry 09:30, exit at target, stop or 15:15. If stop and target fall in the same 15-minute bar, the stop is assumed first.

Development: Jul 2022-Dec 2024, 180 settings tried. Final: Jan 2025-Oct 2026 (saved bars end 26 Oct 2026), once.

**Settings that passed all three development checks (90%+ won, net profit, 30+ trades): 0.**

## Highest-profit settings with 90%+ trades won (development)

None.

## Profitable settings with the most trades won (development)

None.

## Final check, 2025-26 (once)

Chosen on development: surest 10% of days, target 1.0%, stop 1.0%, slippage 0.03%.

- Slippage 0.03%: 54 trades, 44% won, net Rs -3,990.
- Slippage 0.05%: 54 trades, 43% won, net Rs -5,283.

**Pass (90%+ won, profit, 30+ trades in 2025-26): NO.**

