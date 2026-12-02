# Sample data report (Kotak 1-minute)

Made by `tools/download_kotak_sample.py` from `run_20261129_094405_065627`: 2026-09-01 to 2026-11-27.
It reports what was checked. **It does not declare the data correct and it does not test any strategy.**

## Completeness and basic checks

| Stock | NSE days | Days missing | Candles | Unreadable | Impossible | Repeated times | Outside 9:15-3:29 | Days with missing minutes | Missing minutes |
|---|---|---|---|---|---|---|---|---|---|
| RELIANCE | 60 | 1 | 21242 | 0 | 10 | 0 | 0 | 59 | 883 |
| HDFCBANK | 60 | 1 | 21242 | 0 | 18 | 0 | 0 | 59 | 883 |
| INFY | 60 | 1 | 21242 | 0 | 13 | 0 | 0 | 59 | 883 |
| CONCORDBIO | 60 | 1 | 21581 | 0 | 15 | 0 | 0 | 45 | 544 |
| JSWDULUX | 60 | 0 | 20291 | 0 | 22 | 0 | 0 | 58 | 2209 |

A missing minute may mean no trade happened, or that data is missing.

## Compared with NSE daily files

Open, high or low differing by more than 0.5%. The closing price is not compared, because NSE's close is calculated differently from the last minute's price.

| Stock | Days that differ | Days not in NSE files | Middle volume (candles / NSE) |
|---|---|---|---|
| RELIANCE | 2 | 0 | 0.947 |
| HDFCBANK | 2 | 0 | 0.960 |
| INFY | 2 | 0 | 0.954 |
| CONCORDBIO | 43 | 0 | 1.002 |
| JSWDULUX | 35 | 0 | 1.001 |

First differences per stock (day, field, Kotak, NSE, Kotak / NSE). A steady ratio far from 1 on days before a large drop suggests older prices were adjusted.

- RELIANCE 2026-09-18 low: 1238.3 / 1226.4 / 1.010
- RELIANCE 2026-11-02 high: 1281 / 1300 / 0.985
- RELIANCE days missing (first 10): 2026-11-08
- HDFCBANK 2026-09-29 high: 715.95 / 722.7 / 0.991
- HDFCBANK 2026-11-06 open: 758.55 / 764.4 / 0.992
- HDFCBANK days missing (first 10): 2026-11-08
- INFY 2026-09-29 high: 1004.8 / 1015.4 / 0.990
- INFY 2026-10-01 high: 1029.5 / 1035 / 0.995
- INFY days missing (first 10): 2026-11-08
- CONCORDBIO 2026-09-01 open: 729.45 / 1458.9 / 0.500
- CONCORDBIO 2026-09-01 high: 749.7 / 1499.4 / 0.500
- CONCORDBIO 2026-09-01 low: 721.2 / 1442.4 / 0.500
- CONCORDBIO 2026-09-02 open: 742.5 / 1485 / 0.500
- CONCORDBIO 2026-09-02 high: 746.4 / 1492.8 / 0.500
- CONCORDBIO 2026-09-02 low: 720.45 / 1440.9 / 0.500
- CONCORDBIO days missing (first 10): 2026-11-08
- JSWDULUX 2026-09-01 open: 316.5 / 3165 / 0.100
- JSWDULUX 2026-09-01 high: 316.9 / 3169 / 0.100
- JSWDULUX 2026-09-01 low: 310 / 3100 / 0.100
- JSWDULUX 2026-09-02 open: 314.34 / 3143.4 / 0.100
- JSWDULUX 2026-09-02 high: 318 / 3180 / 0.100
- JSWDULUX 2026-09-02 low: 308.56 / 3085.6 / 0.100
- JSWDULUX: the ISIN changed in the NSE files during this period. Only the newest ISIN was requested.

## Can a 1-minute candle show what happened first?

Paper's entry (break of the first 5 minutes) and stop (10% of 14-day daily movement). No volume filter, no profit calculation. 'Order unknown' means the entry candle also reached the stop level and we cannot tell whether that happened before or after entry.

| Stock | Days measured | Days skipped | Entries | Order unknown | Share of entries |
|---|---|---|---|---|---|
| RELIANCE | 49 | 10 | 38 | 7 | 18.4% |
| HDFCBANK | 41 | 18 | 33 | 4 | 12.1% |
| INFY | 46 | 13 | 40 | 8 | 20.0% |
| CONCORDBIO | 31 | 28 | 28 | 0 | 0.0% |
| JSWDULUX | 24 | 36 | 21 | 0 | 0.0% |

## Size
Saved compressed replies: 1.20 MB for 105598 candles. For about 90 million candles this suggests about 1.0 GB (a rough estimate).

## Not checked
Delisted stocks, older years, other stocks, corporate-action records and live prices.

## How far back does Kotak's history go? (RELIANCE, 30 days from each date)

| Asked from | Days with data | Candles | First day received | Problem |
|---|---|---|---|---|
| 2022-01-03 | 21 | 7917 | 2022-01-03 | - |
| 2022-07-04 | 22 | 8195 | 2022-07-04 | - |
| 2023-07-03 | 22 | 8192 | 2023-07-03 | - |
| 2024-07-01 | 21 | 7875 | 2024-07-01 | - |
| 2025-07-01 | 22 | 8249 | 2025-07-01 | - |

This checks one stock at a few dates. It does not show that every day or stock is available.
