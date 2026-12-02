# Platform gaps: what is being closed (started 30 Nov 2026)

The owner said "start platform gaps". This covers a future-data checker and data checks only. Nothing is bought, no
broker is connected and real orders stay off.

## 1. Where the tool is behind other platforms
| Gap | State |
|---|---|
| Future-data checker | Done for the old intraday rules: 39 days (Feb and Mar 2022), 149 versions, **no entry or checked exit changed**; both cheating rules caught (`FUTURE_DATA_CHECK_RESULT.md`, with its limits) |
| Option minute data | Checked below. Nothing bought or downloaded |
| Company announcement data | Checked below. Nothing downloaded |
| Live prices, live practice trading | Not started: needs a permitted price feed |
| Real orders | Off. Only after a strategy passes, practice and written approval |
| Easy rule builder | Not started |

## 2. Option minute data (needed to test option buying)
| Source | What its pages say | Cost and catch |
|---|---|---|
| Dhan Data API | Expired index and stock options, minute level, last 5 years, strikes near the current price only (up to 10 each side, per the docs) | **Rs 499 plus tax a month** (about Rs 589 with 18% GST), **over the Rs 500 data budget**. The old free offer is discontinued. Needs a Dhan account. A user report on GitHub says some rows were missing; not checked |
| Upstox expired-contract API | 1-minute and other candles for expired contracts; its own pages disagree on some intervals; history limit not stated | Needs **Upstox Plus** and an Upstox account. Current price not confirmed |
| Kotak | No official statement found on expired option contracts | Run `Check Kotak FnO Data.bat` in market hours |

Pages read on 30 Nov 2026:
- https://dhan.co/support/platforms/dhanhq-api/what-are-the-available-api-subscription-plans-and-how-can-i-subscribe-to-them/
- https://dhan.co/support/platforms/dhanhq-api/is-the-dhanhq-data-api-subscription-free-if-i-execute-a-minimum-number-of-trades-every-month/
- https://docs.dhanhq.co/docs-export.md
- https://upstox.com/developer/api-documentation/get-expired-historical-candle-data/

**Order:** run the free Kotak check first. A paid source needs the owner's approval and a budget change, and a small
completeness check before any strategy test. Terms for storing the data have not been checked for Dhan.

## 3. Company announcements (needed to test news with price and volume)
| Point | Finding |
|---|---|
| NSE website | A web search quotes NSE's terms as banning systematic or automated data collection, including scraping. The terms page itself **timed out** when fetched, so confirm it by hand: https://www.nseindia.com/static/nse-terms-of-use. **The tool will not collect announcements from NSE automatically.** |
| BSE official product | BSE sells corporate data, including announcements, as files. Price, announcement history depth and terms **not found** |
| Times | A BSE announcement page shows when the exchange received and published it. Whether bulk files carry the same times is **not confirmed** |
| Free third-party feeds | They exist; their right to share the data and their accuracy are **not checked**, so they are not used |

**State: no suitable source is confirmed.** The news route cannot be tested yet.

Open choices for the owner:
1. Ask BSE's data sales for price, history, publication times and personal-use terms.
2. If the NSE website offers a manual file download, read its terms first; a few files saved by hand could be used to
   check whether times are complete. Nothing is approved until the terms are read.
