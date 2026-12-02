# Why the worst months happen (REAL prices, 2022 - Nov 2026)

Made by `tools/worst_month_study.py`. A trade's result counts in the month it settles.

## L1 best (credit >= 5%, Rs 1 lakh)

- 210 trades, 11 lost. Losses Rs 115,040; average loss Rs 10,458 vs average win Rs 2,442.
- Losers by side: put 9, call 2; all trades by side: put 153, call 56, call+put 1.
- Losing expiries: 9 for 11 losers (largest cluster 2 on one expiry).

### The 6 worst months

- **2026-03: Rs -16,643 (-16.6%)**: 4 losing of 13 trades
  - A put spread, in 2026-03-06 -> 2026-03-17: Rs -3,682; VIX 19.9, NIFTY 5-day -4.1%, below 20-day average, sold strike 3.1% away, NIFTY moved -3.6% to expiry (worst -5.3%)
  - I put spread, in 2026-03-17 -> 2026-03-30: Rs -6,634; VIX 19.8, NIFTY 5-day -2.8%, below 20-day average, sold strike 4.6% away, NIFTY moved -5.3% to expiry (worst -5.3%)
  - A put spread, in 2026-03-18 -> 2026-03-30: Rs -29,187; VIX 18.7, NIFTY 5-day -0.4%, below 20-day average, sold strike 3.1% away, NIFTY moved -6.1% to expiry (worst -6.1%)
  - B put spread, in 2026-03-18 -> 2026-03-24: Rs -7,436; VIX 18.7, NIFTY 5-day -0.4%, below 20-day average, sold strike 3.1% away, NIFTY moved -3.6% to expiry (worst -5.3%)
- **2022-06: Rs -13,924 (-13.9%)**: 2 losing of 10 trades
  - A put spread, in 2022-06-03 -> 2022-06-16: Rs -29,604; VIX 20.0, NIFTY 5-day +1.4%, above 20-day average, sold strike 3.2% away, NIFTY moved -7.4% to expiry (worst -7.4%)
  - A put spread, in 2022-06-10 -> 2022-06-23: Rs -6,306; VIX 19.6, NIFTY 5-day -2.3%, below 20-day average, sold strike 3.1% away, NIFTY moved -4.0% to expiry (worst -5.6%)
- **2025-12: Rs 1,030 (1.0%)**: 1 losing of 3 trades
  - D call spread, in 2025-12-17 -> 2025-12-23: Rs -3,283; VIX 9.8, NIFTY 5-day +0.2%, below 20-day average, sold strike 1.1% away, NIFTY moved +1.4% to expiry (worst +1.4%)
- **2023-09: Rs 1,268 (1.3%)**: 0 losing of 1 trades
- **2025-10: Rs 1,310 (1.3%)**: 0 losing of 1 trades
- **2022-12: Rs 1,310 (1.3%)**: 0 losing of 1 trades

### Losers vs winners at entry

| | Trades | VIX | NIFTY 5-day % | Above 20-day average | Sold strike % away |
|---|---|---|---|---|---|
| losers | 11 | 19.8 | -0.4 | 9% | 3.1 |
| winners | 199 | 17.7 | -0.5 | 44% | 3.1 |

## L2 frequent (no filter, Rs 1.5 lakh)

- 944 trades, 35 lost. Losses Rs 344,918; average loss Rs 9,855 vs average win Rs 936.
- Losers by side: put 21, call 13, call+put 1; all trades by side: put 629, call 269, call+put 46.
- Losing expiries: 29 for 35 losers (largest cluster 2 on one expiry).

### The 6 worst months

- **2026-03: Rs -30,927 (-20.6%)**: 5 losing of 24 trades
  - A put spread, in 2026-02-25 -> 2026-03-10: Rs -27,010; VIX 13.5, NIFTY 5-day -1.3%, below 20-day average, sold strike 3.1% away, NIFTY moved -4.8% to expiry (worst -5.7%)
  - A put spread, in 2026-03-06 -> 2026-03-17: Rs -3,682; VIX 19.9, NIFTY 5-day -4.1%, below 20-day average, sold strike 3.1% away, NIFTY moved -3.6% to expiry (worst -5.3%)
  - I put spread, in 2026-03-17 -> 2026-03-30: Rs -6,634; VIX 19.8, NIFTY 5-day -2.8%, below 20-day average, sold strike 4.6% away, NIFTY moved -5.3% to expiry (worst -5.3%)
  - A put spread, in 2026-03-18 -> 2026-03-30: Rs -29,187; VIX 18.7, NIFTY 5-day -0.4%, below 20-day average, sold strike 3.1% away, NIFTY moved -6.1% to expiry (worst -6.1%)
  - B put spread, in 2026-03-18 -> 2026-03-24: Rs -7,436; VIX 18.7, NIFTY 5-day -0.4%, below 20-day average, sold strike 3.1% away, NIFTY moved -3.6% to expiry (worst -5.3%)
- **2022-02: Rs -25,764 (-17.2%)**: 2 losing of 17 trades
  - A put spread, in 2022-02-15 -> 2022-02-24: Rs -30,081; VIX 20.6, NIFTY 5-day +0.5%, below 20-day average, sold strike 3.2% away, NIFTY moved -6.4% to expiry (worst -6.4%)
  - B put spread, in 2022-02-21 -> 2022-02-24: Rs -25,016; VIX 22.9, NIFTY 5-day +2.2%, below 20-day average, sold strike 3.2% away, NIFTY moved -5.6% to expiry (worst -5.6%)
- **2022-01: Rs -21,905 (-14.6%)**: 1 losing of 15 trades
  - A put spread, in 2022-01-17 -> 2022-01-27: Rs -31,342; VIX 16.8, NIFTY 5-day +1.7%, above 20-day average, sold strike 3.0% away, NIFTY moved -6.5% to expiry (worst -6.5%)
- **2023-07: Rs -15,684 (-10.5%)**: 2 losing of 13 trades
  - C call spread, in 2023-06-23 -> 2023-07-06: Rs -15,888; VIX 11.2, NIFTY 5-day -0.9%, below 20-day average, sold strike 3.1% away, NIFTY moved +4.5% to expiry (worst +4.5%)
  - C call spread, in 2023-07-07 -> 2023-07-20: Rs -1,731; VIX 11.5, NIFTY 5-day +0.7%, above 20-day average, sold strike 3.2% away, NIFTY moved +3.3% to expiry (worst +3.3%)
- **2024-12: Rs -12,671 (-8.4%)**: 3 losing of 15 trades
  - A put spread, in 2024-12-13 -> 2024-12-26: Rs -14,909; VIX 13.1, NIFTY 5-day +0.4%, above 20-day average, sold strike 3.1% away, NIFTY moved -4.1% to expiry (worst -4.8%)
  - B put spread, in 2024-12-13 -> 2024-12-19: Rs -2,898; VIX 13.1, NIFTY 5-day +0.4%, above 20-day average, sold strike 3.1% away, NIFTY moved -3.3% to expiry (worst -3.3%)
  - A put spread, in 2024-12-16 -> 2024-12-26: Rs -8,305; VIX 14.0, NIFTY 5-day +0.2%, above 20-day average, sold strike 3.1% away, NIFTY moved -3.7% to expiry (worst -4.4%)
- **2025-03: Rs -7,640 (-5.1%)**: 2 losing of 13 trades
  - D call spread, in 2025-03-04 -> 2025-03-06: Rs -11,803; VIX 13.8, NIFTY 5-day -2.1%, below 20-day average, sold strike 1.2% away, NIFTY moved +2.1% to expiry (worst +2.1%)
  - C call spread, in 2025-03-10 -> 2025-03-20: Rs -1,956; VIX 14.0, NIFTY 5-day +1.5%, below 20-day average, sold strike 3.1% away, NIFTY moved +3.3% to expiry (worst +3.3%)

### Losers vs winners at entry

| | Trades | VIX | NIFTY 5-day % | Above 20-day average | Sold strike % away |
|---|---|---|---|---|---|
| losers | 35 | 16.8 | -0.1 | 40% | 3.1 |
| winners | 909 | 14.4 | +0.1 | 54% | 3.1 |


# Round W1: fixes for the worst months

Made by `tools/worst_month_fix.py`; plan docs/CLIMATE_TEST_PLAN.md round W1. Portfolio capital, hold.

## Development 2022-24

| Setup | Fix | Trades | A month | Won | Net Rs | ROI a month | Worst month | When | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 best | none | 123 | 3.4 | 95.1% | 222,511 | **6.18%** | **-13.9%** | 2022-06 | 7.8% | yes | base |
| L1 best | F1 | 109 | 3.0 | 94.5% | 185,742 | **5.16%** | **-20.3%** | 2022-06 | 12.0% | yes | no |
| L1 best | F2 | 79 | 2.2 | 97.5% | 153,424 | **4.26%** | **-16.3%** | 2022-06 | 10.7% | yes | no |
| L1 best | F2b | 67 | 1.9 | 97.0% | 126,606 | **3.52%** | **-16.3%** | 2022-06 | 10.9% | yes | no |
| L1 best | F3 | 58 | 1.6 | 94.8% | 93,161 | **2.59%** | **-17.3%** | 2022-06 | 13.0% | yes | no |
| L1 best | F4 | 156 | 4.3 | 94.9% | 210,509 | **5.85%** | **-20.1%** | 2022-01 | 4.3% | yes | no |
| L1 best | F1+F2 | 72 | 2.0 | 97.2% | 135,860 | **3.77%** | **-16.3%** | 2022-06 | 11.0% | yes | no |
| L1 best | F1+F4 | 132 | 3.7 | 94.7% | 179,790 | **4.99%** | **-20.1%** | 2022-01 | 8.6% | yes | no |
| L1 best | F1+F2+F4 | 85 | 2.4 | 96.5% | 121,475 | **3.37%** | **-20.1%** | 2022-01 | 8.7% | yes | no |
| L2 frequent | none | 571 | 15.9 | 96.3% | 278,406 | **5.16%** | **-17.2%** | 2022-02 | 20.1% | yes | base |
| L2 frequent | F1 | 398 | 11.1 | 94.7% | 158,392 | **2.93%** | **-15.9%** | 2022-01 | 8.9% | yes | no |
| L2 frequent | F2 | 435 | 12.1 | 96.3% | 182,158 | **3.37%** | **-15.8%** | 2022-01 | 12.1% | yes | no |
| L2 frequent | F2b | 333 | 9.2 | 96.7% | 151,785 | **2.81%** | **-16.8%** | 2022-01 | 7.3% | yes | no |
| L2 frequent | F3 | 167 | 4.6 | 94.0% | 67,764 | **1.25%** | **-12.1%** | 2022-06 | 12.3% | NO | no |
| L2 frequent | F4 | 611 | 17.0 | 96.4% | 299,986 | **5.56%** | **-11.4%** | 2022-02 | 12.7% | yes | yes |
| L2 frequent | F1+F2 | 315 | 8.8 | 94.9% | 113,737 | **2.11%** | **-15.9%** | 2022-01 | 15.1% | NO | no |
| L2 frequent | F1+F4 | 413 | 11.5 | 94.9% | 156,023 | **2.89%** | **-11.4%** | 2024-12 | 7.4% | yes | no |
| L2 frequent | F1+F2+F4 | 323 | 9.0 | 95.0% | 117,343 | **2.17%** | **-10.8%** | 2023-07 | 11.3% | NO | no |

## Final 2025 - Nov 2026 (ONCE, the chosen fix next to no fix) and the whole period

| Setup | Fix | Trades | A month | Won | Net Rs | ROI a month | Worst month | When | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 best | no fix passes development | | | | | | | | | | |
| L2 frequent | none (FINAL) | 373 | 16.2 | 96.2% | 223,192 | **6.47%** | **-20.6%** | 2026-03 | 10.9% | yes |  |
| L2 frequent | none (whole period) | 944 | 16.0 | 96.3% | 505,761 | **5.71%** | **-20.6%** | 2026-03 | 20.1% | yes |  |
| L2 frequent | F4 (FINAL) | 402 | 17.5 | 96.8% | 227,412 | **6.59%** | **-17.2%** | 2026-03 | 8.9% | yes |  |
| L2 frequent | F4 (whole period) | 1012 | 17.2 | 96.5% | 530,732 | **6.00%** | **-17.2%** | 2026-03 | 12.7% | yes |  |

## W1 verdict

- **Passes: card A with a 400-point wing (F4) on the frequent setup** (all attached spreads, no credit filter,
  Rs 1.5 lakh, portfolio capital, hold). 2025 - Nov 2026: **6.59% a month, worst month -17.2% (was -20.6%), 17.5
  trades a month, 96.8% won, drawdown 8.9%**; whole period 6.00%, worst -17.2%.
- Why it works: card A's 500-point wing made each A loss about Rs 29-31k; at 400 points the most it can lose is
  about Rs 26k minus the credit, and it locks less capital, so more trades fit.
- At 2 points slippage per leg it is still profitable (final 3.4% a month) but 2022-24 has a losing year and the
  worst month is -21.5%: it depends on real slippage staying near the measured 0.1-0.2 point (S2 measuring rule).
- Failed: no stacking (F1) and the 20-day trend filter (F2, F2b) block more winners than losers (as R7 found);
  one open spread per side (F3) idles the capital. For the L1 best setup no fix improves its -13.9% dev worst month.
