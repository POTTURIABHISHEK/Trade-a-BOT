# Long term section: plan (1 Dec 2026)

Follows `MARKET_SECTIONS_PLAN.md` (approved 30 Nov 2026): long term gives **information only**, shares first.
This page fixes what the first long-term screen shows and how each figure is worked out, before any figure is seen.

## 1. What the screen is, and is not

| It is | It is not |
|---|---|
| Facts and measurements from saved data, each with its dates and source | A buy, sell, hold or "good company" judgement |
| A list of shares you can search and sort, and one page per share | A ranking of what to buy. Sorting is by a fact, never by a score |
| Honest about gaps: an unknown figure is shown as **not known**, with the reason | Filled in by guess, estimate or AI |

No rule, score or suggestion is added to this section until a written selection rule passes its test (plan section 2).

## 2. Data used (all already saved on this PC)

| Data | Use | Limits |
|---|---|---|
| NSE official daily files, 1 Jan 2016 to the latest saved day | Prices, traded value, series | Not adjusted for splits or bonuses by NSE |
| NSE corporate-action files 2016-2024 (`data/corporate_actions/`) | Splits and bonuses (price adjustment), rights and demergers, dividends | **None after 31 Dec 2024** |
| NIFTY 50 daily closes (`data/daily_prices/index_sector_and_vix/NIFTY.csv`) | Comparison over the same dates | Starts 28 Nov 2016. Closes checked 2022-2024 only (`INDEX_PRICE_CHECK.md`). Price index: no dividends |
| NSE listed-companies list (`data/reference_lists/`) | Company name, listing date, face value | A snapshot; delisted shares may have no name |

**Not available, shown as "not known":** company results, profit, debt, ownership, and dividends after 2024.
They need a permitted source (plan step 2). No paid source is used without approval.

## 3. How each figure is worked out (fixed before results)

- **Adjusted price**: prices before each recorded split or bonus are scaled by its ratio, with the code already
  checked for short-term research (`research_short/`; 552 of 566 checkable splits matched the real price move).
- **Price break**: an overnight move (open against the day before's close) at or below 76% or at or above 132%
  after adjustment. A break whose size matches a common split or bonus ratio, a recorded rights issue or demerger,
  and a recorded split whose ratio disagrees with the price are all **untrusted breaks**. A figure that spans an
  untrusted break is shown as **not known**. Other breaks (likely real crashes or jumps) are counted and shown.
- **Return over 1, 3, 5 and 10 years**: adjusted close at the start (first saved day on or after the start date,
  within 10 calendar days) to the latest close, written per year for periods over one year. Price only: dividends
  are not added. NIFTY over the same two dates beside it.
- **Year by year**: last close of the year before (or first close, marked "part year") to the year's last close.
  Dividend yield for the year (each dividend divided by the real close the day before its ex-date) beside it, 2016-2024.
- **Largest fall**: largest drop from a high close to a later low close, since the last untrusted break; with
  the dates and whether the price has since got back to the high.
- **Price swing (volatility)**: spread of daily moves over the last 250 trading days, scaled to a year.
- **Traded value**: median daily traded value over the last 120 days the share traded. Days traded out of the
  last 250 market days, and days outside the normal EQ series (BE, BZ and similar: restricted or warned shares).
- **Chart**: month-end adjusted close since the last untrusted break, and NIFTY, both set to 100 at the start.

## 4. Use of 2025 and 2026

The screen shows facts up to the latest saved day, because a long-term company page without recent prices is of
no use. **Consequence:** 2025-2026 can no longer be treated as unseen for any future long-term *selection* rule that
the owner has looked at on this screen. Such a rule would need its final check on days after it is written.

## 5. How to run

`Build Long Term Facts.bat` (or `python -I long_term/build_long_term_facts.py`) reads the saved files, writes
`data/long_term/` and `docs/LONG_TERM_DATA_CHECK.md`. It uses no internet. Then `Open Dashboard.bat`, Long term.

## 6. Next steps (each needs the owner)

0. Deciding factors (technical, fundamental, calls, news): see `LONG_TERM_FACTORS_PLAN.md` (2 Dec 2026).
1. Download NSE corporate actions for 2025 and 2026 in the owner's browser, as was done for 2016-2024: this removes
   most "not known" figures for recent years and adds recent dividends.
2. Choose a permitted source for company results, debt and ownership (shareholding pattern).
3. Index funds and ETFs (approved for later).
4. Money rules for long holdings, then a written selection rule and its test, before any suggestion.

## 7. Changed after the first run (1 Dec 2026), and why

The first run (3,397 pages) was read before these changes; they make the screen more honest, not a result better.
1. **Rights issues.** 84 of the 148 recorded breaks in widely traded shares were rights issues only; most moved the
   price under 10% (RELIANCE's 2020 rights: about 1%). A rights-only day whose open stays above 90% of the day before
   is now listed as "small effect, prices not adjusted for it" and no longer makes figures not known. A deeper rights
   issue, any demerger, scheme of arrangement, capital reduction or amalgamation still does.
2. **Index funds and ETFs** (ISIN starting INF) are left out, as approved (shares first). Their unit splits are not in
   the company-action record and showed as untrusted breaks.
3. **Dividends** worded without "Rs" ("Dividend - 1.40 Per Share") are now read, only when "per share" follows the
   number, so a year or a percentage is never read as rupees.
