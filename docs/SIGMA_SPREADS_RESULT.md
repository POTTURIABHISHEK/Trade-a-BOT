# Round S1: strikes set by VIX, every non-expiry day (REAL prices)

Made by `tools/sigma_spreads.py`. Plan: docs/CLIMATE_TEST_PLAN.md round S1.

## Development 2022-24: settings that pass

| Shape | z | Wing | Expiry | Trades | Won | Net Rs | Net Rs (2 pts) | PF | Worst | ROC a month while open |
|---|---|---|---|---|---|---|---|---|---|---|
| condor | 1.75 | 500 | nearest | 54 | 92.6% | 78,130 | 64,095 | 5.04 | -8,409 | 48.3% |
| condor | 1.75 | 500 | after next | 42 | 95.2% | 48,374 | 37,457 | 5.33 | -5,602 | 11.7% |
| condor | 2.0 | 500 | nearest | 30 | 100.0% | 53,230 | 45,433 | inf | 1,013 | 64.2% |
| put | 1.75 | 500 | nearest | 34 | 100.0% | 55,155 | 49,697 | inf | 1,001 | 55.9% |

## Chosen per shape (highest ROC while open) and the final test 2025 - Nov 2026 (ONCE)

| Shape | z | Wing | Expiry | Trades | Won | Net Rs | Net Rs (2 pts) | PF | Worst | ROC a month while open |
|---|---|---|---|---|---|---|---|---|---|---|
| condor (dev) | 2.0 | 500 | nearest | 30 | 100.0% | 53,230 | 45,433 | inf | 1,013 | 64.2% |
| condor (FINAL) | 2.0 | 500 | nearest | 21 | 100.0% | 36,271 | 30,813 | inf | 1,013 | 53.1% | not clear
| put (dev) | 1.75 | 500 | nearest | 34 | 100.0% | 55,155 | 49,697 | inf | 1,001 | 55.9% |
| put (FINAL) | 1.75 | 500 | nearest | 18 | 100.0% | 29,094 | 26,365 | inf | 1,014 | 55.1% | not clear
| call: nothing passes development | | | | | | | | | | |

## Verdict, round S1 (2 Dec 2026)

Not attached. The settings that pass 2022-24 (100% won) trade only on rich-premium days, about 1 a month per
shape; in 2025 - Nov 2026 they won 100% again but with 18-21 trades, under the 30-trade minimum of the plan.
The FREQUENT settings (300-580 trades in 2022-24, 89-98% won) fail on costs: e.g. call spread 1.25 sigma / 400,
nearest expiry: 538 trades, 94.6% won, Rs +70,163 at 1 point slippage per leg, Rs -14,700 at 2 points. On ordinary
days the edge is about Rs 130 a trade, the same as one extra point of slippage on two legs.
Real bid / ask spreads recorded live (Kotak, 1 Dec 2026, only 10 NIFTY option quotes): 0.1-0.3 points, so the
1-point assumption is conservative; the 2-point check is a stress test. More live quotes are needed to settle it.

## Round S2: frequent settings (choice on 2022-24 at 1 point; final once at 1 point)

| Shape | z | Wing | Expiry | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | PF | Worst | Per month | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| call | 1.75 | 200 | nearest | 2022-24 | 207 | 98.6% | 17,517 | -25,768 | 1.98 | -10,599 | 5.8 |  |
| call | 1.75 | 200 | nearest | 2025-26 FINAL | 238 | 96.2% | -16,299 | -64,912 | 0.70 | -12,902 | 10.3 | not clear |

Verdict S2: the only frequent setting chosen (call spread 1.75 sigma / 200, nearest; 5.8 trades a month in 2022-24,
98.6% won, Rs +17,517 at 1 point) FAILED 2025 - Nov 2026 even at 1 point: 238 trades, 96.2% won, Rs -16,299, PF
0.70. No put or condor setting had 200+ trades and passed 2022-24. Nothing added to WATCH.
Measured slippage: `tools/measured_spreads.py` (stress = 2 x 90th-percentile half spread, at least 0.5 point, once
200+ quotes on 10+ days). Now: 10 quotes, 1 day, half spread median 0.09, 90th percentile 0.15 point: not valid yet.
