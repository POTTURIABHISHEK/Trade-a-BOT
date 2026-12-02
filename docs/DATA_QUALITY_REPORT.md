# Data quality report

Made by `tools/check_all_data.py` on 28 Nov 2026, 23:20 India time. It reads `data/` and repairs nothing.
A file with no problem found is **not** proven correct: only the checks listed here were run.
Whole histories were checked, so one old problem flags a file. A live decision checks only the recent part it uses.
Limits come from `config/data_checks.toml` and are **proposed, not approved**.
Per-file results are in `data/quality_results/`.

## 1. NSE daily files
- Files: 2702, from 2016-01-01 to 2026-11-27. Rows: 5,209,586. Files that could not be read: 0.
- Rows with problems: none found. Repeated stock rows in a day: 0.
- Weekdays with no file: 155. These may be holidays or missing files: **not checked against an official holiday list**.

### Splits and bonuses (EQ series, neighbouring days)
- Days where the previous-close column differs from the earlier file's close by over 0.5%: 3.
- Close-to-close moves over 20%: 2,263 (previous-close column unchanged: 2,262, previous-close column was changed too: 1).

Examples of falls near or beyond half (see `data/quality_results/nse_large_falls.csv`):

| Day | Stock | Close day before | NSE previous close | Close | Kind |
|---|---|---|---|---|---|
| 2016-09-21 | JMTAUTOLTD | 46.85 | 46.85 | 25.55 | previous-close column unchanged |
| 2024-09-20 | RITES | 683.45 | 683.45 | 373.2 | previous-close column unchanged |
| 2025-12-22 | KMEW | 3265.6 | 3265.6 | 1786.2 | previous-close column unchanged |
| 2022-12-27 | FILATEX | 88.75 | 88.75 | 48.55 | previous-close column unchanged |
| 2023-05-11 | SIRCA | 615.55 | 615.55 | 336.75 | previous-close column unchanged |
| 2020-10-15 | SDBL | 55.3 | 55.3 | 30.4 | previous-close column unchanged |
| 2025-07-04 | PARAS | 1697.6 | 1697.6 | 933.6 | previous-close column unchanged |
| 2019-06-27 | AVADHSUGAR | 626.3 | 626.3 | 344.45 | previous-close column unchanged |

A large fall can be a split, a bonus, another corporate action or a real fall. This data alone does not say which.
**Do not use these prices across such days without a dated corporate-action list.**

## 2. Per-stock price files
Counts are files. One file can have several problems; 'broken rows' includes the two lines under it. Missing days are compared with the days that have an NSE file, between the file's own first and last day. NSE sometimes trades on a weekend; many sets lack those sessions.

| Check | index_sector_and_vix | daily_prices_fo_list | daily_prices_all_stocks | daily_prices_etf | main_set | second_intraday_set | hourly_prices |
|---|---|---|---|---|---|---|---|
| files | 19 | 293 | 2613 | 6 | 388 | 203 | 339 |
| no problem found by these checks | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| broken rows | 0 | 0 | 343 | 0 | 355 | 203 | 323 |
| wrong kind of file | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| empty | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fewer than the minimum history | 4 | 0 | 53 | 1 | 0 | 0 | 0 |
| open or close outside high-low | 0 | 0 | 328 | 0 | 355 | 203 | 323 |
| negative volume | 0 | 0 | 0 | 0 | 199 | 147 | 0 |
| ends before the newest NSE day | 0 | 19 | 3 | 0 | 388 | 203 | 339 |
| has missing weekdays | 15 | 259 | 1554 | 5 | 208 | 203 | 204 |
| missing weekend special sessions | 15 | 293 | 2611 | 6 | 216 | 203 | 200 |
| has gaps inside a day | 0 | 0 | 0 | 0 | 281 | 203 | 150 |
| has a large unexplained move | 2 | 79 | 1282 | 0 | 110 | 98 | 157 |

## 3. Do the daily sets agree with NSE? (latest 250 NSE days, stocks in the F&O-list set)
- `daily_prices_fo_list`: 268 stocks, 65,899 day-prices compared. Differ by more than 1.0%: 395 (0.6%), in 8 stocks.
- `daily_prices_all_stocks`: 267 stocks, 65,675 day-prices compared. Differ by more than 1.0%: 395 (0.6%), in 8 stocks.
Differences may come from price adjustments or from errors. This report does not decide which.

## 4. Recorded live quotes
Age = save time minus the exchange's last update for that stock; limit 5 s. A quiet stock can have an old update time even when the feed works. This also depends on the PC clock.

| Day | First | Last | Snapshots | Longest silence (s) | No buy or sell price | Crossed | Middle age at save |
|---|---|---|---|---|---|---|---|
| 20261028 | 12:32 | 15:32 | 862 | 17 | 14.9% | 365 | 0 s, 7.7% older than limit |
| 20261029 | 09:19 | 15:32 | 1626 | 19 | 0.5% | 75 | 1 s, 2.1% older than limit |
| 20261030 | 09:15 | 15:32 | 1629 | 33 | 18.3% | 72 | 0 s, 9.0% older than limit |
| 20261106 | 11:04 | 15:32 | 852 | 4944 | 10.2% | 370 | 6 s, 83.8% older than limit |
| 20261110 | 07:20 | 15:00 | 2627 | 7784 | 100.0% | 0 | no usable update time |
| 20261111 | 09:15 | 15:32 | 1646 | 32 | 18.5% | 158 | 1 s, 6.7% older than limit |
| 20261112 | 09:15 | 15:32 | 1640 | 54 | 16.3% | 75 | 0 s, 5.7% older than limit |
| 20261113 | 09:14 | 15:32 | 1643 | 51 | 0.6% | 71 | 0 s, 1.5% older than limit |
| 20261116 | 09:15 | 15:32 | 1974 | 124 | 1.1% | 225 | 1 s, 2.4% older than limit; 0.0% without a time |
| 20261117 | 09:20 | 15:32 | 2840 | 1728 | 12.4% | 0 | 1 s, 4.8% older than limit |
| 20261118 | 09:46 | 15:32 | 3022 | 19 | 23.4% | 0 | 2 s, 13.7% older than limit |
| 20261119 | 09:33 | 15:32 | 2681 | 139 | 16.3% | 296 | 2 s, 11.2% older than limit |
| 20261123 | 10:27 | 12:34 | 1379 | 1496 | 100.0% | 0 | no usable update time |
| 20261124 | 12:39 | 15:32 | 3767 | 153 | 100.0% | 0 | no usable update time |
| 20261125 | 09:14 | 15:32 | 1749 | 544 | 14.3% | 380 | 0 s, 3.9% older than limit |
| 20261126 | 09:14 | 15:32 | 1723 | 532 | 0.4% | 74 | -0 s, 2.1% older than limit |
| 20261127 | 09:10 | 15:32 | 3324 | 3630 | 0.5% | 152 | 0 s, 9.3% older than limit |

## Not checked
Options files, news files, official holidays, corporate actions, provider licences, and any live feed.
