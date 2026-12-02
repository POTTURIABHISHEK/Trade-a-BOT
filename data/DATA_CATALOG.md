# Data catalog

Copied from the old Abhi-Trading folder on 28 Nov 2026. The originals were only read.
**6637 files, 2136 MB. Copies that differ from their original: 0.**
`copy_record.csv` links every file to its old location. This is a one-time copy: it does not update itself.

**Trust levels:** Use = suitable after normal data checks. Research only = known limits. Check before use = not yet verified.

| Folder in data/ | Old folder | Files | MB | Trust |
|---|---|---|---|---|
| `daily_prices/nse_official_daily_files` | `market_data/bhav/raw` | 2702 | 365 | Use |
| `daily_prices/market_holidays` | `market_data/bhav` | 1 | 0 | Check before use |
| `daily_prices/index_sector_and_vix` | `market_data/daily_index` | 19 | 3 | Use |
| `options_end_of_day` | `market_data/fo` | 6 | 387 | Research only |
| `recorded_live_quotes` | `output/live` | 61 | 56 | Research only |
| `news_history` | `output/news` | 5 | 1 | Research only |
| `reference_lists` | `market_data` | 1 | 0 | Check before use |
| `intraday_prices_with_gaps/main_set` | `market_data` | 388 | 310 | Research only |
| `needs_checking_before_use/second_intraday_set` | `market_data/deep` | 203 | 295 | Check before use |
| `needs_checking_before_use/hourly_prices` | `market_data/60m` | 339 | 88 | Check before use |
| `needs_checking_before_use/daily_prices_fo_list` | `market_data/daily` | 293 | 50 | Check before use |
| `needs_checking_before_use/daily_prices_all_stocks` | `market_data/daily_all` | 2613 | 580 | Check before use |
| `needs_checking_before_use/daily_prices_etf` | `market_data/daily_etf` | 6 | 1 | Check before use |

## daily_prices/nse_official_daily_files
- **What:** NSE daily files, one per trading day, named YYYYMMDD
- **Why keep it:** Main daily history; includes delisted stocks
- **Be careful:** Prices need split and bonus handling before use. An earlier check found 2,702 files from 2016 with no repeats.

## daily_prices/market_holidays
- **What:** Date list kept by the old downloader
- **Why keep it:** Helps tell a holiday from a missing day
- **Be careful:** Also appears to list weekends; confirm against the official holiday calendar.

## daily_prices/index_sector_and_vix
- **What:** Daily NIFTY, broad indices, sectors and India VIX
- **Why keep it:** Market condition and comparison
- **Be careful:** Check the original provider and permitted use. **Not usable as history (one row or none): COMMODITIES_SECTOR.csv, FIN_SECTOR.csv, MEDIA_SECTOR.csv, SERVICES_SECTOR.csv.**
- **Candle size found** (from the latest rows of each price file): daily: 15 files

## options_end_of_day
- **What:** One row per option contract per day (selected days only for stocks)
- **Why keep it:** Daily options research
- **Be careful:** END OF DAY ONLY: it cannot test intraday options entries or exits. Many contracts did not trade.

## recorded_live_quotes
- **What:** Quotes recorded by the old tool, with its paper trades and feed health
- **Why keep it:** Real buy and sell prices for replay tests
- **Be careful:** Earlier check: few days are complete; 23 Nov looked frozen without buy and sell prices.

## news_history
- **What:** Headlines (titles only) and the old news method's records
- **Why keep it:** Testing news formats and AI handling
- **Be careful:** A few weeks only. It cannot prove that news rules make money.

## reference_lists
- **What:** List of NSE listed companies
- **Why keep it:** Matching symbols to company names
- **Be careful:** A snapshot; check its date before use.

## intraday_prices_with_gaps/main_set
- **What:** Per-symbol price files used by the old tool for intraday work
- **Why keep it:** Early intraday research
- **Be careful:** Earlier check: many watched stocks have missing or old history. NIFTY_recent_backup is a backup file: do not count it as a second index. **Found 1 Dec 2026:** in `NIFTY.csv`, the rows checked from Jul 2022 to Jan 2025 are NIFTYBEES fund prices (same as `NIFTYBEES.csv`, about 175-265), not the index; rows checked from Aug 2026 are index values. Where it changes was not checked. Do not use it as the NIFTY index.
- **Candle size found** (from the latest rows of each price file): 15-minute: 388 files

## needs_checking_before_use/second_intraday_set
- **What:** A second per-symbol intraday set (old folder name: deep)
- **Why keep it:** May fill some intraday gaps
- **Be careful:** Compare with the main set first.
- **Candle size found** (from the latest rows of each price file): 15-minute: 203 files

## needs_checking_before_use/hourly_prices
- **What:** Per-symbol hourly prices (old folder name: 60m)
- **Why keep it:** Longer-view research
- **Be careful:** Check provider, adjustments and zero volumes.
- **Candle size found** (from the latest rows of each price file): 60-minute: 339 files

## needs_checking_before_use/daily_prices_fo_list
- **What:** Per-symbol daily prices (old folder name: daily)
- **Why keep it:** Convenient daily history
- **Be careful:** Check how it differs from the NSE files. Choosing stocks from today's list can flatter past results.
- **Candle size found** (from the latest rows of each price file): daily: 293 files

## needs_checking_before_use/daily_prices_all_stocks
- **What:** Per-symbol daily prices for a wider list (old folder name: daily_all)
- **Why keep it:** Convenient long history
- **Be careful:** Check provider and adjustments. An earlier check found one unreadable file named _index.
- **Candle size found** (from the latest rows of each price file): daily: 2612 files

## needs_checking_before_use/daily_prices_etf
- **What:** Daily ETF prices
- **Why keep it:** Comparison with simple investments
- **Be careful:** Check provider and adjustments.
- **Candle size found** (from the latest rows of each price file): daily: 6 files

## daily_prices/nse_downloads (made here, not copied)
- **What:** NSE end-of-day files exactly as downloaded by `tools/download_nse_daily.py` (`YYYYMMDD_bhav.csv.zip`, `YYYYMMDD_indices.csv`) and `download_record.csv` (time, fingerprint, result of every fetch).
- **Why keep it:** proof of where each new `nse_official_daily_files/YYYYMMDD.csv` and NIFTY / India VIX row came from.
- **Be careful:** the converted day file keeps only EQ, BE and BZ shares, like the copied files. Index files were copied once to `index_sector_and_vix/originals_before_download/` before the first added row.

## long_term (made here, not copied)
- **What:** Long-term facts per share (`summary.json`, `companies/share_<SYMBOL>.json`), made by `long_term/build_long_term_facts.py` from the NSE daily files, company-action files and NIFTY closes.
- **Why keep it:** The Long term screen reads it. It can be rebuilt at any time (Build Long Term Facts.bat).
- **Be careful:** Information only. Splits, bonuses and dividends are recorded to 2024 only; figures crossing a later split show as not known. See `docs/LONG_TERM_DATA_CHECK.md`.
- **`cache/market_matrix.npz`:** price table saved by `long_term/strategy_search.py`; delete it after new prices are saved.
- **`paper/`:** long-term PAPER trading (`long_term/paper_long_term.py`): `paper_trades.csv` (append-only, never edit), `paper_state.json` (open slots), `PAPER_REPORT.md`. Not rebuilt; deleting it restarts the paper record.
- **Saved by hand (kept when rebuilt):** `fundamentals/` (results and shareholding files) and `calls/<SYMBOL>/` (call and meeting transcripts), read by the deciding factors (`docs/LONG_TERM_FACTORS_PLAN.md`). Empty until a permitted source is chosen.

## The 5-minute gap
Price files whose latest rows are 5-minute candles: **0**. This looks only at the copied files with a `datetime` column.
The planned 5-minute entry test needs suitable 5-minute history.

## Not copied
Passwords, `.env`, keys, cookie files, caches and logs. Old paper accounts and test reports stay where they are, for reference.
