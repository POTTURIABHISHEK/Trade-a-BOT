# Kotak sample: review (29 Nov 2026)

Reads `SAMPLE_DATA_REPORT.md` (made by the tool) together with a closer look at the saved files. Sample: 5 stocks, 1 Sep to 27 Nov 2026, 1-minute, 105,598 candles. **No strategy was tested.**

## Result
**Good enough to plan the full download, after the points below are handled.** It is not shown that the whole history is complete or correct.

| Point | What was seen | Reading of it |
|---|---|---|
| History depth | RELIANCE returned data for 30-day requests from Jan 2022, Jul 2022, Jul 2023, Jul 2024 and Jul 2025 | The 2022 start date may be kept. One stock, five dates only |
| January 2022 count | 7,917 candles on 21 days: 377 a day, more than the 375 normal minutes | **Not explained.** Those prices were not saved. Check before the full download |
| Faulty 9:15 candles | 73 candles: only the opening price lies outside that candle's high-low. In all 73 it equals NSE's official open (allowing for the price adjustment below). Overall 290 of 295 opens at 9:15 matched | Likely the pre-market auction price is used as the open but left out of high and low (**inference**) |
| Other faulty candles | 5 with negative volume, none at 9:15 | Keep rejecting |
| Older prices | CONCORDBIO before 4 Nov is exactly 0.5 times NSE; JSWDULUX before 22 Oct exactly 0.1 times. On or after, 1.0 | Kotak appears to adjust older prices for splits or bonuses. No corporate-action record was checked |
| Volume on those days | About 1.0 times NSE both before and after | Volume appears **not** adjusted. The test skips stocks while a move over 20% is in the past 15 days; smaller adjustments are not caught |
| Remaining price differences | After allowing for the 0.5 and 0.1 factors, few open, high or low differ by more than 0.5% (RELIANCE, HDFCBANK, INFY 2 each; CONCORDBIO 0; JSWDULUX 1) | Close match in this sample. Close prices not compared |
| Minutes after 3:14 PM | RELIANCE, HDFCBANK and INFY normally end at 3:14; the other two run to 3:29 | Fits the closing auction for stocks with derivatives from 3 Aug 2026. Seen in secondary sources, circulars on those times not opened |
| Other missing minutes | CONCORDBIO 543, JSWDULUX 2,209 | No trade or missing data: cannot tell. Mostly less busy than the other three (not measured) |
| 8 Nov 2026 | In the NSE files (a Sunday), absent from 4 Kotak stocks | A special session is likely; not confirmed |
| Entry and stop in the same minute | RELIANCE 7 of 38, HDFCBANK 4 of 33, INFY 8 of 40, other two 0 | Up to 1 in 5 entries is decided by the stop-first choice. No volume filter was applied, and days with a faulty candle were left out |
| Size | 1.20 MB for 105,598 candles | About 1 GB per 90 million candles (rough) |

## Decision needed before any strategy result: the 9:15 candle
| Choice | Effect |
|---|---|
| **A (recommended):** for the 9:15 candle only, when the **only** fault is the open outside high-low, widen high or low to include the open, and count every case | Matches how NSE's daily range includes the open. When the open is the extreme, it sets the breakout level |
| B: skip that stock for the day | Skips many days: 8 to 17 per stock in this sample of about 60. Skipped days might differ from the rest |

The saved files stay unchanged either way.

## Closing time change
Secondary sources report that from **7 Dec 2026** the closing auction moves to 3:30 to 3:40 PM ([summary](https://accelpix.com/blog/sebi-closing-auction-session-new-timings-december-2026/)). So the last continuous-trading minute may differ between periods. The test closes from 3:10 PM, before either time. **Check the exchange circular, and your broker's automatic square-off time, before live use.**

## January 2022 check (29 Nov 2026, run by the owner)
Figures: `JANUARY_2022_CHECK.md`. Every day has 375 normal-hours candles plus 2 extras; no repeated times. The 377 count is explained. A closer look at the saved file (RELIANCE only) found **two time-stamp patterns**:

| | 3 to 21 Jan (15 days) | 24 Jan to 1 Feb (6 days) |
|---|---|---|
| One-price candle with about 0.75-0.83% of the day's volume (pre-open) | 9:08 | 9:07 |
| Tiny candle, usually one price | 9:15 | 9:14 |
| First busy candle | **9:16** | **9:15** |
| Last candle with price movement | **15:30** | **15:29** |

**Reading (inference, strong for these days):** on 3 to 21 Jan the times are **one minute late** compared with the later days and the 2026 sample. Moving them back one minute makes the two patterns line up. Uncorrected, the "first 5 minutes" on such days would be a tiny candle plus only 4 real minutes, and the last minute would be thrown away. How widely this happens in other months and stocks is **not known**.

Also seen: on 3 to 5 Jan the 9:08 price matches NSE's official open (after the price scale), while the 9:15 open in the 2026 sample matched NSE's open. So the older data keeps the pre-open trade in its own candle. The opening price and range may not mean exactly the same in all years. RELIANCE 2022 prices are about 0.454 times NSE's, steady across high and low: older prices adjusted (likely a later bonus and demerger; not checked against records).

### Checked across all downloaded stocks (29 Nov 2026, part of the download, time stamps only)
25 of 37 date blocks were fully saved: 507 days, 3 Jan 2022 to 20 Jan 2024. No trade or result was worked out.
- The rule moves **15 days, all 3 to 21 Jan 2022**. On each, 100% of the 246 stocks have a 15:30 candle.
- On every other day checked, at most 0.4% have one (5 days have any; highest 1 of 236 on 29 Jun 2022). So the 50% line is far from both groups.
- The shared 15:30 pattern is confirmed for these stocks. That the times are late, and not something else, is still the inference above. **Later dates were not checked.**

### Rule (choice A, approved by the owner on 29 Nov 2026, before any result; in the code)
For each day: if at least half of that day's downloaded stocks have a candle stamped 15:30, treat that whole day's times as one minute late and move them back one minute, before every other rule. Count and list those days. It reads the whole day only to learn the time-stamp format, not to choose trades. The other choice is to leave such days out.
