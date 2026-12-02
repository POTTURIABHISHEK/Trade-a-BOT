# Opening range breakout: test plan (version orb-in-1)

**Approved by the owner on 29 Nov 2026, with 9:15 rule A. No real result exists.** The data-handling rules added while building, listed below, were approved by the owner later the same day, before any result. The numbers are in `config/orb_test.toml`. They are fixed before testing, so a result cannot shape them.

## The rule in plain words
1. Each day, take the 200 busiest NSE stocks, judged **only on earlier days**. Keep price at least Rs 100 and normal daily movement at least 1% of price.
2. At 9:20, keep stocks whose first-5-minute volume is at least their 14-day average. Take the 20 highest.
3. First 5 minutes up: **buy** if the price breaks their high. Down: **short** if it breaks their low. Unchanged: nothing.
4. Skip if the price jumps more than half a stop past that level. Only the first breakout of each stock counts.
5. Stop: 10% of the 14-day normal daily movement. No target.
6. No new entry from 2:45 PM. Close from 3:10 PM.

## Money limits in the test
Rs 60,000 with no borrowing; risk up to Rs 150 per trade including expected costs; at most Rs 30,000 in one stock; 2 open; 3 new a day; no new trade after 2 losses that day or when the Rs 900 daily room is too small. Price jumps can make a real loss larger than planned.

## Changes from the paper
| Paper (US) | Our test | Why |
|---|---|---|
| Price over $5, volume 1 million, daily movement over $0.50 | Busiest 200, Rs 100, 1% | Indian market |
| Up to 20 positions | 2 open, 3 a day | Approved limits |
| Up to 4 times borrowed money | None | Approved limit |
| Risk 1% per position | Rs 150 | Approved Medium limit |
| Hold to the end of the day | Close from 3:10 PM | Approved time |
| No entry-jump limit stated in our notes | Half a stop | A suggestion must not chase the price |

**So the paper's results do not carry over.** This tests our version.

## 9:15 candle (approved: choice A)
When the only fault is that the 9:15 open lies outside high-low, high or low is widened to include the open. Each correction is counted. Saved files are not changed. On the real sample it corrected 73 candles; 5 candles with negative volume stayed faulty.

## Added while building (approved by the owner on 29 Nov 2026, before any result)
| Rule | Why |
|---|---|
| A day counts as a normal session only if at least half of its chosen stocks (those Kotak has) show all five opening candles. Other days are not traded and not part of the 14-day volume average. They are listed in the result | NSE files include short special sessions. Counted as normal, one day missing from Kotak would make every stock be skipped for 14 days. The same rule would also hide a provider outage, so check the list |
| Candles outside 9:15 to 3:29 are not used; exact repeats are used once; a stock-day with two different candles for one minute is left out. All counted | The January 2022 count is above 375 a day |
| A stock is matched in Kotak's current list by exact name and a known ISIN, or by exact ISIN if renamed. Others are reported as not found | No guessing |
| Download only 2022 to 2024 first, and 2025 to 2026 only after a pass | Less data saved, and the final period stays unseen |
| A download piece that fails in two working runs is reported as unavailable. If over 2% are unavailable, the download is not complete | Gaps must be visible |

## Pass marks (all must be met)
First period 2022 to 2024. Final period 2025 to 27 Nov 2026, **opened only if the first period passes**.

| Check | Mark |
|---|---|
| Profit after charges and slippage | Above zero in each period |
| Profit with higher slippage | Above zero in each period |
| Trades | At least 200 in total, 50 in the final period |
| Profit without the best 5% of trades | Above zero |
| Largest fall, closed trades | Rs 6,000 or less (each period's first check and both together) |

If it fails, it is recorded as failed. A changed rule is a new version, and every version is counted. Once the final period has been seen, it is no longer unused data. A pass means "test on paper next", **not** "will make money".

## Warning: costs are large compared with this stop
Worked example, stop 0.28% of price, share prices Rs 300 to 3,000, computed with the test's own code. It is arithmetic, not a market result.

| Slippage assumed, each side | Price loss at the stop | Charges | Slippage | Costs compared with the price loss |
|---|---|---|---|---|
| 0.05% | about Rs 76 to 83 | about Rs 33 to 34 | about Rs 27 to 30 | **about 0.8 times** |
| 0.10% | about Rs 67 to 68 | about Rs 32 | about Rs 48 to 49 | **about 1.2 times** |

At 0.05%, price must move about 0.8 of a stop in our favour just to cover costs. Slippage is an **assumption**; paper trading must measure it. We have not tested whether the rule earns enough to cover this.

## Charges used
| Charge | Value |
|---|---|
| Brokerage | Rs 10 or 0.05% per order, whichever is lower (Kotak regular order; [Kotak plan page](https://www.kotakneo.com/pricing/trade-free-plan/), seen as a search summary) |
| Securities transaction tax | 0.025%, selling side |
| Exchange | 0.00307% each side (sources ranged 0.00297% to 0.00345%) |
| SEBI | 0.0001% each side |
| Stamp duty | 0.003%, buying side |
| GST | 18% on brokerage, exchange and SEBI charges |

Mostly from [broker and blog pages](https://dematopen.com/learn/intraday-brokerage-charges/). **Confirm with a current Kotak charge sheet or contract note.** Today's rates are applied to all past years.

## How the test leans against the strategy
- Entry and stop in one candle with unknown order: counted as stopped out. The report counts these trades.
- A price that opens past the stop exits at that worse price.

## Not modelled
Circuit limits, whether a stock could be shorted, unfilled or part-filled orders, **your delay in placing a suggested order**, one trade per sector, symbol renames and ISIN changes. Several of these can make real results worse.

## Price floor fix (approved by the owner on 29 Nov 2026, before any result)
"Keep price at least Rs 100" is now judged on **NSE's official opening price of that day**. Before, the code read Kotak's price, which is lowered after later splits and bonuses, so it used knowledge from the future (`DATA_GAP_SCAN.md`, point 5). The number Rs 100 is unchanged.

## One-minute time shift (approved: choice A, 29 Nov 2026, before any result)
The January 2022 check found days whose times appear one minute late (evidence: RELIANCE only; the reason is an inference). When at least half of a day's downloaded stocks have a candle stamped 15:30, all that day's times move back one minute before any other rule. The result page lists every such day. Saved files are not changed. Details: `SAMPLE_DATA_REVIEW.md`.

## What exists and what does not
| Part | State |
|---|---|
| Decision code, charges, minute-by-minute engine, pass marks, 9:15 rule | Built, tested with made-up data |
| 5-stock Kotak sample | Run on 29 Nov (`SAMPLE_DATA_REVIEW.md`) |
| January 2022 check | Run on 29 Nov (`SAMPLE_DATA_REVIEW.md`) |
| Full download (resumes after a stop) | Built, tested with made-up replies, not yet run. For 2022 to 2024: 518 stocks, about 9,700 requests, roughly 6 hours (estimate). Kotak's rate limits are not known |
| Loading, approval block, record of runs, locked final period, result page | Built, tested with a made-up download |

The approval is tied to a code of the rules: changing a number cancels it. The record of runs is an ordinary file; deleting it by hand would defeat it. Kotak's data terms question is still open.

## Data limits
How far back the 1-minute history goes (if it starts after January 2022, change the test dates before any result), whether the provider adjusts for splits, covers delisted stocks and has gaps. Stocks it lacks would make the past look different from what really happened. A full download covers more than 200 different stocks over the years; its size is unknown, and the C: drive had about 13 GB free on 29 Nov.
