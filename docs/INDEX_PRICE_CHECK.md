# NIFTY daily price check

Made by `tools/check_index_prices.py`; limits are at the top of that file.

| Check | Result |
|---|---|
| Broken rows, 2017-2024 | 0 of 1,975 |
| NSE weekdays with a share file but no NIFTY row, 2017-2024 | 0 |

## Closing prices, 2022-2024

| Reading | Days compared | Typical gap | Limit | Days outside | Passed |
|---|---|---|---|---|---|
| Index value in the options file | 121 | 0.000% | 0.10% | 0 | **yes** |
| Level from call and put prices | 739 | 0.051% | 0.50% | 0 | **yes** |

## What this does not show

- **Open, high and low are not confirmed.** NSE's NIFTY 50 files for 2017-2024 are still needed for that.
- Closes for 2017-2021 are not compared (no options file for those years).
- The options file also comes from NSE, so this shows the two saved sets agree.
