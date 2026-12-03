# Long term deciding factors: plan (2 Dec 2026)

Owner (2 Dec 2026): for long term, use the company's conference calls and meetings, the technical and fundamental
factors and the news, combine them, and say whether a share is good to buy or not, and why.

This page fixes every factor, its limits and the test **before any result is seen**, as for every other section.
It follows `MARKET_SECTIONS_PLAN.md`: no buy or sell suggestion is shown until a written rule passes its test and the
owner approves it. Until then the screen shows a **factor readout**: each factor's figure, which side it falls on,
and the exact reason. It does not show a verdict.

## 1. How every factor is shown

Each factor gives: its figure, a side (**supports**, **against**, **neutral** or **not known**), one sentence saying
why, and where the figure came from with its date. A factor whose data is missing or untrustworthy is **not known**,
never guessed. Facts are worked out as of one day and use only data saved or filed on or before that day.

## 2. Technical factors (from saved prices: available now)

Rows are the days the share traded, adjusted for recorded splits and bonuses. A factor whose look-back crosses an
untrusted price break (`LONG_TERM_PLAN.md` section 3) is not known.

| Key | Factor | Figure | Supports | Against |
|---|---|---|---|---|
| trend | Long trend | close against its 200-day average | 2% or more above | 2% or more below |
| momentum | 12-month strength | change from 252 to 21 rows back, minus NIFTY over the same dates | 5 points or more ahead | 5 points or more behind |
| strength3 | 3-year strength | yearly rate over 3 years minus NIFTY's | 3 points a year or more ahead | 3 points a year or more behind |
| fromHigh | Distance from 1-year high | close against the highest close of the last 250 rows | within 15% | 40% or more below |
| swing | Price swing | spread of daily moves, last 250 rows, scaled to a year | 30% or less | 50% or more |
| fall3 | Largest fall in 3 years | largest drop from a high close to a later low close | smaller than 35% | 60% or more |
| liquidity | Traded value | median daily traded value, last 120 rows | Rs 5 crore or more | under Rs 50 lakh |
| restricted | Exchange restrictions | days outside the EQ series, last 250 rows | none | any |

## 3. Fundamental factors (need a permitted source: not known until one is chosen)

Read from `data/long_term/fundamentals/<SYMBOL>_years.csv` (year_end, filed_on, sales, operating_profit, interest,
net_profit, eps, equity, total_debt, cash_from_operations, financial, source) and `<SYMBOL>_holding.csv`
(quarter_end, filed_on, promoter_pct, pledged_pct, source). Only rows filed on or before the as-of day are used.

| Key | Factor | Supports | Against |
|---|---|---|---|
| sales3 | Sales growth, yearly rate over 3 years | 10% or more | below 0% |
| profit3 | Net profit growth, yearly rate over 3 years | 10% or more | below 0%, or a loss in the latest year |
| roe | Return on equity (profit / average equity), latest year | 15% or more | below 8% |
| debt | Debt / equity, latest year (not used for banks and finance companies) | 0.5 or less | 1.5 or more |
| margin | Operating margin, latest year minus 3 years before | up 1 point or more | down 3 points or more |
| cash | Cash from operations / net profit, last 3 years together | 0.8 or more | below 0.5 |
| interestCover | Operating profit / interest, latest year (not used for finance companies) | 5 or more | below 2 |
| promoter | Promoter holding, latest quarter minus 4 quarters before | not down | down 2 points or more |
| pledge | Promoter shares pledged, latest quarter | none | 10% or more |
| valuation | P/E now against the median of its last 5 year-end P/Es | at or below the median | 1.5 times the median or more |

## 4. Management calls and meetings (need the files: not known until saved)

Transcripts of earnings calls, investor meetings and AGMs, as filed by the company with the exchange, saved as
`data/long_term/calls/<SYMBOL>/<YYYY-MM-DD>.txt` or `.pdf` (the date is the call day). Audio recordings are not
read: the filed transcript is used. Scoring uses fixed phrase lists (`long_term/call_factors.py`) and quotes the
sentences that scored, so every reading can be checked by hand. A call older than 200 days is not used.

| Key | Factor | Supports | Against |
|---|---|---|---|
| callTone | Tone of the latest call: (positive phrases - caution phrases) / all scored phrases | +0.25 or more | -0.10 or less |
| callChange | Latest tone minus the call before | up 0.10 or more | down 0.15 or more |
| guidance | Guidance raised or cut in the latest call (sentences quoted) | raised | cut or withdrawn |

## 5. News (saved headlines: available from 1 Dec 2026, very few per share)

From `data/news_live/headlines.csv` (tag `stock:<SYMBOL>`, scored as in `NEWS_PLAN.md`), last 90 days.

| Key | Factor | Supports | Against |
|---|---|---|---|
| newsTone | Average headline score, at least 3 headlines | +0.3 or more | -0.3 or less |
| newsWarnings | Serious-event words (fraud, raid, default, insolvency, auditor or CFO resigns, pledge invoked, rating downgrade, SEBI order) | never supports | any |

## 6. Combining (draft rule, written now, not shown until it passes)

- **Technical side strong:** at least 6 of the 8 technical factors known, at least 5 support, at most 1 against.
- **Fundamental side strong:** at least 8 of 10 known, at least 6 support, none against among debt, cash, pledge.
- **Calls and news clear:** no news warning, and the call tone is not against.
- Draft long-term rule: all three. Only the technical side can be tested now (section 7). The rest is tested when
  its data exists, with the same kind of test.

## 7. Test of the technical side (fixed before any result)

- As-of days: the last market day of 2017 to 2023. Dev: 2017-2020. Final: 2021-2023, run once.
- Shares: a page on the Long term screen (not funds), traded on the as-of day in EQ, median traded value over the
  last 120 rows at least Rs 1 crore, and at least 6 technical factors known.
- Outcome: change from the as-of close to the close one year later (last row on or before the same date a year
  later; a share that stops trading uses its last close), minus NIFTY over the same dates. A share with an untrusted
  break in that year is left out and counted.
- Reported: for each factor, the median outcome of shares on the supports side and the against side; for the draft
  technical rule, the passing shares against all eligible shares, each year and each period.
- **Pass** (both dev and final): passing shares' median outcome at least 3 points above all eligible shares',
  their share beating NIFTY at least 5 points higher, at least 30 passing shares a year on average, and the passing
  median above the eligible median in at least 3 of 4 dev years and 2 of 3 final years.
- If it passes, the owner decides whether the technical side may be shown as part of a verdict. If it fails, the
  factors stay as a readout only, and the result is written as it is.
- 2025-2026 is not used: it has been seen on the Long term screen (`LONG_TERM_PLAN.md` section 4).

## 8. Result of the technical test (2 Dec 2026, run once, nothing changed after)

Full figures: `LONG_TERM_FACTORS_TEST.md`. **The draft technical rule did not pass.** Its passing shares did better
than all eligible shares in both periods (dev median -8.1 against -15.4 points; final +7.5 against +4.6), but the
"beat NIFTY" margin was under 5 points in both, and the final median margin was under 3 points.

What the single factors showed, in both periods (a finding, not a rule):
- **Same direction in dev and final:** long trend (above the 200-day average), 12-month strength, being near the
  1-year high, and no exchange restrictions. Shares on the supports side of these did better.
- **The other way round:** a low price swing and a small 3-year fall went with *worse* next-year results in both
  periods. As written, these two count calm shares as "supports"; the test says that did not help in 2017-2024.
- **No clear effect:** 3-year strength against NIFTY.

What follows: the factors stay a readout, with no verdict. A new technical rule using only the four consistent
factors may be written, but 2017-2024 has now been seen and 2025-2026 is already seen on the screen, so such a rule
would need its final check on days after it is written (from about December 2027 for a one-year outcome). The
owner decides whether to write it.

## 9. Portfolio backtest on all saved prices (owner, 2 Dec 2026: "back test on the data we have")

Written before running. Research only: it does not change the result in section 8 and is not a final check.
- Every quarter-end (last market day of Mar, Jun, Sep, Dec) from Dec 2017 to Sep 2026, pick shares as in section 7
  (EQ, median traded value at least Rs 1 crore, 6+ technical factors known), hold equal amounts to the next
  quarter-end (the last period ends on the latest saved day), then pick again.
- Portfolios: **All eligible** (baseline); **Draft rule** (section 6, as written); **Four consistent** (trend,
  12-month strength, near the 1-year high and no restrictions all on the supports side). The four-consistent
  portfolio was chosen *after* seeing section 8, so its 2017-2024 figures are flattering by construction; only
  its 2025-2026 figures are less so, and those days were already seen on the screen.
- Cost: 0.3% of the value bought or sold each time a holding changes (exchange charges, tax, spread).
- A share that stops trading uses its last close; a share with an untrusted break inside a quarter is left out of
  that quarter and counted. Prices only (no dividends), and NIFTY is a price index too.
- Reported per portfolio: growth of Rs 100, yearly rate, worst fall from a high (quarter ends), quarters ahead of
  NIFTY, average number of shares, and each calendar year's return; split 2018-2020, 2021-2024 and 2025-2026.

## 10. Strategy search to beat NIFTY (owner, 2 Dec 2026: "not satisfied, we have not beaten NIFTY")

Written before running. The section 9 portfolios held about 250 shares, so they behaved like the whole market.
This round tests **concentrated, ranked** portfolios built on well-known, published ideas (12-month momentum,
risk-adjusted momentum as used by NSE's Nifty200 Momentum 30 index, nearness to the 52-week high, a market trend
filter, low volatility). The list is fixed now; nothing is added after seeing results in this round.

**Universe each month-end:** EQ on that day, no day outside EQ in the last 250 rows, at least 260 clean rows (no
untrusted break in the look-back), and among the 300 shares with the highest median traded value over 120 rows.
**Rebalance:** last market day of each month, Dec 2017 to the latest saved day; equal amounts; 0.3% cost on each
rupee bought or sold. A share that stops trading or reaches an untrusted break is sold at its last clean close and
that money earns nothing until the next month-end. Cash earns 5% a year (a liquid fund, assumed).

| Name | Picks |
|---|---|
| MOM12-30 | top 30 by change from 252 to 21 rows back |
| RAMOM-30 | top 30 by risk-adjusted momentum: average of (6-month change / yearly swing) and (12-month change / yearly swing), both ending 21 rows back |
| RAMOM-15 | as RAMOM-30, top 15 |
| RAMOM-50 | as RAMOM-30, top 50 |
| RAMOM-30-Q | as RAMOM-30, picked only at quarter-ends |
| RAMOM-30-TF | as RAMOM-30, but all cash when NIFTY closes below its 200-day average on the month-end |
| HIGH-30 | top 30 by close / highest close of 250 rows, among shares above their 200-day average |
| LOWVOL-30 | the 30 with the lowest yearly swing |
| DRAFT-30 | shares passing the draft technical rule, top 30 by RAMOM |

**Judged by:** yearly rate, worst fall, months ahead of NIFTY, in 2018-2020, 2021-2024 and 2025-2026.
**Walk-forward:** from January 2020, each calendar year uses the one candidate whose yearly rate divided by its worst
fall (both from Jan 2018 to the end of the year before) was best. This is the fairest figure this data can give.
**Counted as beating NIFTY only if** the walk-forward result is ahead of NIFTY in 2020-2024 **and** in 2025-2026,
and its worst fall is no deeper than NIFTY's plus 10 points. Even then it is not a passed rule: every day used has
been seen. It would go to **paper tracking from December 2026** (monthly picks saved, no money) for at least 12
months before the owner decides on real use.

### Result of section 10 (2 Dec 2026, run once; full figures `LONG_TERM_STRATEGIES.md`)

- Concentrated momentum beat NIFTY clearly over 2018-2026 (RAMOM-15 +25.0% a year, MOM12-30 +21.0%, RAMOM-30
  +19.4%, against NIFTY +10.5%), but almost all of it came in 2020-2024. In 2025-2026 every momentum strategy was
  behind NIFTY; only RAMOM-30-TF (trend filter, +7.7% a year, worst fall -5.1%) and LOWVOL-30 were ahead.
- **Walk-forward: not ahead of NIFTY by the bar** (2020-2024 +24.2% against +14.2% a year; 2025-2026 -4.6% against
  +4.2%). No candidate was ahead of NIFTY in all three periods.
- Not tuned further on these days. Next, in order: a quality filter from company results (needs the source choice in
  section 3; quality plus momentum is the usual answer to momentum's bad years), then paper tracking from Dec 2026.

## 11. Target loop: trade win rate 90%+ and ROI 60%+ a year (owner, 2 Dec 2026)

Owner's targets: **win rate** = share of closed trades that end above their buy price after costs; **ROI** = yearly
rate of the whole money. Written before running.
- **Trades:** money in N equal slots. At each month-end, empty slots buy the best-ranked shares not already held
  (universe as section 10). Each trade is checked at every close: sold at the close that reaches the profit target,
  or the stop loss, or at the month-end after the longest hold, or at the last clean close if the share stops
  trading or meets an untrusted break. Cost 0.3% each side. Empty slots earn 5% a year.
- **Settings tried by the loop:** profit target (5, 8, 10, 15, 20, 30%, none), stop loss (none, 10, 15, 20, 30%),
  slots (10, 15, 20, 30), longest hold (3, 6, 12, 24 months), ranking (RAMOM, MOM12, HIGH), entry filter (none,
  NIFTY above its 200-day average, share above its 200-day average). Rounds: target x stop, then slots x hold, then
  ranking x filter, then target x stop again.
- **Choosing:** on **development (Jan 2018 - Dec 2022) only**. If some setting meets both targets, the one with
  the highest ROI; otherwise the one closest to both (largest of the smaller of win/90% and ROI/60%).
- **Final:** the chosen setting runs **once** on Jan 2023 - Nov 2026 (seen on the screen, so not unseen, but not used
  for choosing). Reported with the losers: average and worst losing trade, worst fall of the money, trades still open.
- Meeting the targets on development and final would send it to paper tracking, not to real money.

### Result of section 11 (2 Dec 2026; full table `LONG_TERM_TARGET_LOOP.md`)

- **Targets not met.** On development the two pull against each other: 90%+ win rate came only with a 5% profit
  target and no stop (90.7% win, +11.4% a year, losing trades averaging -34.5%); the highest ROI (+24.8% a year)
  came with no target and no stop (55% win). Best ROI at 85%+ win: +18.3% a year.
- Chosen (closest to both): RAMOM top 10, sold after 6 months, no target, no stop. Development +24.8% a year
  (NIFTY about +11%), **final 2023-2026 once: +20.9% a year, 54% win, worst fall -41%** (NIFTY about +9% a year).
- Next as before: quality filter from results, then paper tracking. Not tuned further on these days.

## 12. Loss study and fixes (owner, 2 Dec 2026: "find where we are missing, the issue and the solution")

Written before running. Setting studied: the section 11 choice (RAMOM top 10, 6-month hold, no target, no stop).
- **Why trades lost**, each losing trade given the first cause that fits: crash (-30% or worse); market fall (NIFTY
  -5% or worse during the hold); gave back a gain (was +15% or more on the way); never worked (never +5%); other.
- **Entry facts against results:** distance above the 200-day average, yearly swing, rank when bought, NIFTY's
  3 months before, year bought. **Missed winners:** where each next-6-months' 10 best shares (Rs 10 crore a day or
  more traded) stood in our ranking, and how each part of the ranking did. **Gain given back:** best on the way
  against the end.
- **Fixes tried on development only:** trailing stop from the trade's highest close (none, 15, 20, 25, 30%); skip
  shares more than 30, 50 or 80% above their 200-day average; skip shares with a yearly swing over 40, 50 or 60%;
  no new buys when NIFTY is below its 200-day average. Chosen by ROI a year divided by worst fall (losses matter as
  much as gains). The chosen fix runs **once** on 2023-2026.

### Result of section 12 (2 Dec 2026; full study `LONG_TERM_LOSS_STUDY.md`)

- **Where the loss comes from:** a few single-share collapses (12 of 100 development trades lost 30%+ and made 54%
  of all loss; e.g. HEG -61%, RAIN -48%), plus gains given back (trades averaged +35% at their best, ended +11%).
  In 2023-2026 "never worked" led (38% of loss). Buys after NIFTY fell for 3 months did badly in 2023-2026 (18% won).
- **Missed winners:** the ranking rarely holds the very best shares (2-5% of each half-year's 10 best were in our
  top 10); in 2023-2026, 66% of them were outside the 300 most traded or too newly listed. The top 10 beat ranks
  11-30 by only 3-4 points.
- **Fix chosen on development:** trailing stop 20% from the trade's high, skip shares over 80% above their 200-day
  average or with a swing over 60%, no new buys when NIFTY is below its 200-day average. **Once on 2023-2026: worst fall
  -41.1% -> -23.7%, worst trade -38.5% -> -28.9%, ROI +20.9% -> +14.8% a year (NIFTY about +9%), win 54% -> 47%.**
- What price data cannot see: several of the worst trades fell on company events (results turning down, a short-
  seller report). That is the case for the results quality filter and the serious-event news check (sections 3, 5).

### Owner's correction (2 Dec 2026) and second check

Owner: a fix must raise results, not lower them; win rate under 50% is not acceptable. The section 12 choice used
my measure (ROI per unit of worst fall) instead of the owner's. Re-chosen on development by the owner's measure:
**only fixes that raise both win rate and ROI on 2018-2022**; of 160, one did: skip shares whose yearly swing is
over 60% (dev: win 55.0%, ROI +24.8% -> +31.5%). On 2023-2026: **ROI +20.9% -> +23.5% a year, worst fall -41.1% ->
-31.0%, win 54.2% -> 52.8%**. This is a second look at 2023-2026, so it is weaker evidence than the first.

### Chance of gain by holding time (2 Dec 2026, owner: "win rate must be about 90%, not 50-50")

Measured on the money as a whole, Dec 2017 - Nov 2026, every month-end as a start (windows overlap; 2018-2022 was
used for tuning, so these are not unseen figures):

| Holding time | Momentum top 10 | Same, skip swing over 60% | NIFTY 50 |
|---|---|---|---|
| 1 year | up 64%, ahead of NIFTY 52% | up 68%, ahead 69% | up 75% |
| 2 years | up 77%, ahead 69% | up 85%, ahead 74% | up 87% |
| 3 years | up 97%, ahead 93% | **up 100%, ahead 99%** | up 100% |
| 4 years | up 100%, ahead 98% | up 100%, ahead 100% | up 100% |

Only about 3 separate 3-year periods exist in this data, and NIFTY itself was up in every 3-year window, so this
decade was kind to holders; it says what a 3-year hold did here, not what it will do.

## 13. Paper trading the chosen strategy (owner, 2 Dec 2026: "do the paper trading")

Fixed before any paper result is seen. Code: `long_term/paper_long_term.py`. **Paper only: no broker, no orders,
not a suggestion to buy or sell.**

- Rule (the one chosen in section 12, owner's correction): at each month-end close, rank the 300 most-traded
  eligible shares by risk-adjusted momentum (`ramom`, `strategy_search.features`), skip shares whose yearly swing is
  over 60% and shares already held, and fill each empty slot with the next share. 10 equal slots. A position is
  sold at the first month-end close at least 6 months after its buy. No profit target, no stop loss.
- A position ends early at its last price if its share has an untrusted price break or stops trading for more
  than 10 trading days (same as the backtest).
- Paper money Rs 1,00,000 (Rs 10,000 a slot). Cost 0.3% on each buy and each sell. Empty slots earn nothing.
  Prices only; dividends not counted.
- Start: first buys at the close of the November 2026 month-end (30 Nov 2026), decided only from prices up to that
  close. Nothing is back-dated before that day.
- The record is append-only: `data/long_term/paper/paper_trades.csv` gets one row per buy and per sell, and rows
  already written are never changed. `paper_state.json` holds the open slots. A run only processes saved days
  after the last processed one, so a later code change cannot rewrite the past.
- Measured: money value against Rs 1,00,000 (ROI), NIFTY over the same days, closed trades won/lost. Judged after
  3 years (section "Chance of gain by holding time"); monthly figures are shown but not judged.
- Needs new NSE daily files in `data/daily_prices/nse_official_daily_files` to move forward; with no new files the
  run says what it is waiting for. `tools/download_nse_daily.py` (owner, 2 Dec 2026) fetches them from NSE's public
  archive; `Long Term Paper Trading.bat` runs it first.

## 14. More money to the stronger picks? (owner, 3 Dec 2026)

Owner: "like RATNAVEER, can we allocate more to the more confident stock and less to the less confident one,
instead of the same to all?" Written before any result is seen. Tool: `long_term/weighting_test.py`. Research only.

- "Confidence" may only use what the rule knew on the buy day (its momentum score, its swing). A share that rose
  after the buy (RATNAVEER +16.5% in its first two days) is not more confident; sizing by that would be hindsight.
- Same rule as section 13 (ramom top 10, skip yearly swing over 60%, hold 6 months, 0.3% cost each way). When
  several slots are filled at one month-end, their money is pooled and split by weight; one slot alone stays 1x.
  Every weight is kept between 0.5x and 2x of the equal share (at most 20% of the money in one share at 10 slots).
- Versions, fixed now:
  - EQUAL (today's paper rule);
  - SCORE: weight in proportion to the ramom score;
  - RANK: straight line from 1.5x for the best-ranked pick of that month-end to 0.5x for the last;
  - TOP3: the three best-ranked picks of that month-end 2x, the rest 1x;
  - CALM: weight in proportion to 1 / yearly swing (less money in jumpy shares).
- Periods: build 2017-12 to 2022-12 and final check 2022-12 to 2026-12, same as section 11.
- Pass: a version replaces EQUAL only if in BOTH periods its ROI a year is at least 1 percentage point higher and
  its worst fall is no more than 3 points deeper than EQUAL. Also shown: the average trade return by the pick's
  rank, to see whether a higher rank really did better in the past.
- If one passes, the owner decides; the paper rule changes only from the next month-end after that decision, and
  rows already written are never changed. If none passes, equal slots stay.
