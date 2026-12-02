# Opening range breakout: result, first period (2022-01-01 to 2024-12-31)

**FAILED** the marks written before the test. It is recorded as failed. A changed rule is a new version.

Version orb-in-1. Rules 4181669a996ce157, code ee0a3e9082f57f3d, data 4dcd4af0f129b478. Versions tried so far: 1.

## Pass marks

| Check | Met? | Number found |
|---|---|---|
| first period: profit after costs | **no** | -99,209 |
| first period: profit at higher costs | **no** | -135,643 |
| first period: largest fall within limit | **no** | 101,540 |

## Trades

| | Normal slippage | Higher slippage |
|---|---|---|
| Trades | 1889 | 1888 |
| Profit after charges and slippage, Rs | -99,209 | -135,643 |
| Share of trades with a profit | 11.6% | 11.5% |
| Largest fall, closed trades, Rs | 101,540 | 137,005 |
| Trades decided by the stop-first choice or missing data | 714 | 714 |

## Return on Rs 60,000 (ROI), not compounded

| Year | Trades | Win rate | ROI | ROI at higher slippage |
|---|---|---|---|---|
| 2022 | 600 | 14.0% | -40.7% | -61.1% |
| 2023 | 643 | 10.4% | -57.7% | -80.6% |
| 2024 | 646 | 10.5% | -66.9% | -84.3% |
| All | 1889 | 11.6% | -165.3% | -226.1% |

Average winning trade Rs 590; average losing trade Rs -137. Charges alone: Rs 61,774. Profit before charges (slippage still included): Rs -37,435.

Normal slippage by year and side:

| Group | Trades | Profit, Rs |
|---|---|---|
| 2022 | 600 | -24,428 |
| 2023 | 643 | -34,635 |
| 2024 | 646 | -40,147 |
| buy | 1042 | -67,029 |
| short | 847 | -32,181 |

## How much of the market was really tested

- Normal sessions tested: 724
- Chosen stock-days that had usable data: **94.3%** (136,516 of 144,800). No pass mark covers this: missing stocks can make the past look better or worse than it was.
- Stocks not found in Kotak's current list: 16
- Download pieces that kept failing: 0
- Days not treated as normal sessions (19): 2022-02-24, 2022-03-31, 2022-04-01, 2022-04-04, 2022-04-12, 2022-04-13, 2022-04-18, 2022-04-25, 2022-04-26, 2022-05-04, 2022-06-16, 2022-10-24, 2023-09-13, 2023-09-18, 2023-11-12, 2024-01-20, 2024-03-02, 2024-05-18, 2024-11-01
- Days with times moved back one minute (15): 2022-01-03, 2022-01-04, 2022-01-05, 2022-01-06, 2022-01-07, 2022-01-10, 2022-01-11, 2022-01-12, 2022-01-13, 2022-01-14, 2022-01-17, 2022-01-18, 2022-01-19, 2022-01-20, 2022-01-21
- Skipped stock-days, daily history short or has a move over 20% (possible split): 767
- Skipped stock-days, earlier opening volume missing: 4,341
- Skipped stock-days, no NSE price for today: 33
- Skipped stock-days, no minute data today: 3,143
- candles outside 9:15 to 3:29 not used: 63,154

Not modelled: see `ORB_TEST_PLAN.md`. Past results do not promise future results.
