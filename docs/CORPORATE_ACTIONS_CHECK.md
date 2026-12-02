# Corporate actions check

Made by `research_short/check_corporate_actions.py`. Files: 9 (CF-CA-equities-01-01-2016-to-31-12-2016.csv, CF-CA-equities-01-01-2017-to-31-12-2017.csv, CF-CA-equities-01-01-2018-to-31-12-2018.csv, CF-CA-equities-01-01-2019-to-31-12-2019.csv, CF-CA-equities-01-01-2020-to-31-12-2020.csv, CF-CA-equities-01-01-2021-to-31-12-2021.csv, CF-CA-equities-01-01-2022-to-31-12-2022.csv, CF-CA-equities-01-01-2023-to-31-12-2023.csv, CF-CA-equities-01-01-2024-to-31-12-2024.csv).
Source: NSE corporate actions (equity), downloaded 1 Dec 2026 in the owner's browser (owner approved).

- Read: 643 split or bonus lines, 307 rights, demerger or similar
- Unreadable split or bonus lines: 0
- Left out after a hand check (`data/corporate_actions/not_applied.toml`): 1
  - DVL 2021-08-05

## Splits and bonuses against the real price move (ex-date open or close / previous close, within 15%)

| Outcome | Stock-days |
|---|---|
| matches the price move at the open | 552 |
| not traded in EQ/BE around the ex-date | 45 |
| matches at the close (odd opening price) | 7 |
| differs from the price move | 6 |

**559 of 565 checkable stock-days match.**

## Differences to read (not corrected)

A difference can be a big real move that day, a ratio NSE worded unusually, or an action missing from the file. The tests use NSE's ratio; stocks below should be read before relying on their results.

| Stock | Ex-date | Ratio from file | Seen at open | Seen at close |
|---|---|---|---|---|
| AHLEAST | 2022-10-06 | 0.667 | 0.528 | 0.502 |
| MAHESHWARI | 2020-10-13 | 0.500 | 0.583 | 0.600 |
| PRAKASHSTL | 2016-03-03 | 0.100 | 0.116 | 0.120 |
| SAKUMA | 2024-08-09 | 0.200 | 0.237 | 0.240 |
| VCL | 2023-02-15 | 0.500 | 0.580 | 0.605 |
| VSTIND | 2024-09-06 | 0.091 | 0.106 | 0.108 |

## Dividends

- Read: 11094 stock-days with a dividend (2016-2024). Two lines for the same stock and day are not added together; the larger is kept.
- Unreadable (no amount in NSE's wording; left out, a dividend is small): 21
  - MENONBE 31-Jul-2017: Interim Dividend
  - SRF 16-Aug-2017: Interim Dividend
  - STAN 08-Mar-2018: Dividend
  - STAN 09-Aug-2018: Interim Dividend
  - COLPAL 05-Apr-2019: Interim Dividend
  - GENESYS 18-Sep-2019: Annual General Meeting/Dividend - Rs.0125 Per Share
  - STAN 07-Mar-2019: Dividend
  - STAN 08-Aug-2019: Interim Dividend
  - STAN 05-Mar-2020: Dividend
  - CANTABIL 12-Feb-2021: Interim Dividend
  - ASAHISONG 22-Sep-2022: Annual General Meeting/Dividend - Rs  Per Share
  - GRINFRA 17-Nov-2022: Interim Dividend
  - MSUMI 12-Aug-2022: Annual General Meeting/Dividend - Rs  Per Share
  - VEDL 09-Mar-2022: Interim Dividend
  - VIPIND 08-Mar-2022: Interim Dividend
  - PLASTIBLEN 23-Jun-2023: Annual General Meeting/Dividend - Rs  Per Share
  - TORNTPOWER 22-Feb-2023: Interim Dividend - Rs 09 Per Share / Special Dividend - Rs 13 Per Share
  - TRIVENI 01-Sep-2023: Annual General Meeting/Dividend - Rs  Per Share
  - PRIMESECU 20-Jun-2024: Annual General Meeting /Dividend - 1 Rs Per Share
  - SIYSIL 15-Jul-2024: Annual General Meeting/Dividend - Rs  Per Sh/
  - TTKHLTCARE 16-Jul-2024: Annual General Meeting/Dividend - Rs10 Per Sh/

### Dividends of 10% or more of the previous close

The price should fall by about the dividend at the open.

| Stock | Ex-date | Dividend (Rs) | Previous close | Ex-date open | Fall at open |
|---|---|---|---|---|---|
| ASTERDM | 2024-04-23 | 118 | 513.35 | 397 | Rs 116.35 |
| BANCOINDIA | 2020-03-18 | 20 | 101.45 | 79.45 | Rs 22.00 |
| BPCL | 2021-09-16 | 58 | 489.95 | 437.5 | Rs 52.45 |
| HINDZINC | 2016-04-06 | 24 | 186.75 | 163 | Rs 23.75 |
| IDFC | 2023-02-13 | 11 | 90.8 | 79.3 | Rs 11.50 |
| INGERRAND | 2018-05-24 | 202 | 874.65 | 632.05 | Rs 242.60 |
| IVC | 2020-11-02 | 0.6 | 4.85 | 4.05 | Rs 0.80 |
| MANAKSIA | 2020-03-05 | 7.5 | 49.65 | 42 | Rs 7.65 |
| NLCINDIA | 2020-03-05 | 7.06 | 60.25 | 52 | Rs 8.25 |
| NMDC | 2016-02-24 | 9.5 | 93.2 | 82 | Rs 11.20 |
| POLYPLEX | 2021-02-17 | 100 | 911.2 | 820 | Rs 91.20 |
| TVTODAY | 2023-02-13 | 67 | 307.65 | 240 | Rs 67.65 |
| UFO | 2020-03-11 | 15 | 127.25 | 111.75 | Rs 15.50 |
| VARDHACRLC | 2016-03-17 | 5 | 39.35 | 34.5 | Rs 4.85 |
| VARDHACRLC | 2021-10-28 | 25 | 72.35 | 51 | Rs 21.35 |
| WEIZMANIND | 2020-03-16 | 10 | 23.35 | 14 | Rs 9.35 |
| XCHANGING | 2023-07-28 | 15 | 118.2 | 103 | Rs 15.20 |
