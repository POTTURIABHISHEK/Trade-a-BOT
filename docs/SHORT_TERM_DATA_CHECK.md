# Short-term research: check of the daily data

NSE daily files from 2016-01-01 to 2024-12-31. **Files from 2025 on were not opened.** No strategy was tested and no profit was calculated.

## Basic checks

| Check | Result |
|---|---|
| Files read | 2,229 |
| Share rows (series EQ, BE, BZ) | 4,003,107 |
| Rows with unreadable numbers | 0 |
| Rows with impossible prices | 0 |
| Same share and series twice in a day | 0 |
| Share names seen | 3,150 |
| Names not seen in the last 90 days (stopped, renamed or moved) | 810 |
| Names first seen after the first 90 days | 1,553 |
| Times a share code (ISIN) appears under a different name | 298 |
| Times a name's share code (ISIN) changed | 362 |

Trading days per year: 2016: 247, 2017: 248, 2018: 246, 2019: 245, 2020: 252, 2021: 248, 2022: 248, 2023: 246, 2024: 249

Gaps of more than 5 calendar days: none

## Splits and bonuses

NSE's previous-close column matched our last saved close (within 0.5%) in **3,972,982 of 3,972,993** next-day pairs (100.00%).

Known example dates (checked against the files; the dates themselves are from general knowledge):

| Share | Date | Our last close | NSE previous close | Open that day | Adjusted by NSE? |
|---|---|---|---|---|---|
| RELIANCE | 2017-09-07 | 1645.4 | 1645.4 | 823 | **no** |
| TCS | 2018-05-31 | 3514.1 | 3514.1 | 1734 | **no** |
| INFY | 2018-09-04 | 1434.25 | 1434.25 | 722 | **no** |
| HDFCBANK | 2019-09-19 | 2187.75 | 2187.75 | 1099.9 | **no** |
| EICHERMOT | 2020-08-24 | 21702.4 | 21702.4 | 2199.45 | **no** |
| TATASTEEL | 2022-07-28 | 959.4 | 959.4 | 98.1 | **no** |
| NESTLEIND | 2024-01-05 | 27116.4 | 27116.4 | 2754 | **no** |

**Large overnight price breaks** (open at or below 76%, or at or above 132%, of the day before):

| Group | All shares | Widely traded shares |
|---|---|---|
| All large breaks | 2,965 | 109 |
| Size looks like a common split or bonus | 2,097 | 104 |
| ...and the share code also changed | 120 | 9 |
| Size does not look like one | 868 | 5 |

"Widely traded" means the top 200 by middle daily traded value over the earlier 120 days. It is not known for the first months. A matching size is a **guess, not proof**: a real crash or a demerger can look the same.

**What prices alone cannot find:** small bonuses and splits (for example 1 bonus for 5 or 10), demergers with small effect, rights issues and dividends. These need a dated record of corporate actions.

Full list: `data/quality_results/short_term_price_breaks_2016_2024.csv`.

## Index for comparison

The saved NIFTY file has 1,996 of the 2,229 share trading days. Missing: 233, for example 2016-01-01, 2016-01-04, 2016-01-05, 2016-01-06, 2016-01-07, 2016-01-08.
