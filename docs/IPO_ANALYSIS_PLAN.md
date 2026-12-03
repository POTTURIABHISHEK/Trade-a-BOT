# IPO in-depth analysis: plan and check rules (30 Nov 2026, written before any real IPO was analysed)

Asked by the owner: download the prospectus, study it in depth, say whether it looks positive or negative, and help
decide. Builds on section 4 of `MARKET_SECTIONS_PLAN.md`.

**The limits drawn below are proposals. They have not been tested on past IPOs. The owner approves or changes them.**

## 1. The decision: APPLY or DENY
**Changed by the owner on 30 Nov 2026:** every report ends in APPLY or DENY. This replaces the earlier rule that no
apply or skip is shown before a test on past IPOs.

| Result on the checks (section 4) | Decision |
|---|---|
| Mostly positive | **APPLY** |
| Mixed, Mostly negative, Serious concerns, Not enough information | **DENY** |

The report always gives the reason, and says when DENY is only because figures are missing. **The rule has not been
tested on past IPOs**, and every report says so. It does not predict allotment, listing price or profit. The tool
never applies.

## 2. Steps
1. **Get the prospectus** (RHP): the owner pastes a link from SEBI, NSE or BSE and the tool downloads that one file, or
   the owner saves it by hand and gives the file. The tool does not search or collect from these websites.
   The owner checks each website's terms. Main-board issues first.
2. **Read it:** text is taken page by page. A scanned page with no text is counted and reported.
3. **Find:** the important parts, likely lines for each figure, and warning words, each with its page number.
4. **Confirm:** the owner enters each figure with the page it came from. **A figure without a page counts as unknown.**
   Pages are numbered as the PDF file counts them, which can differ from the printed number.
5. **Check:** fixed rules below. AI is not used. (A labelled AI summary may come later, with separate approval.)

Warning words alone decide nothing: a prospectus often uses them to say a problem does **not** exist.

## 3. The checks
Money figures are for the last three full years, oldest first, all in the same unit, from the restated accounts.
| Check | Good | Watch | Concern | Serious |
|---|---|---|---|---|
| Sales growth (per year, over the period) | 10% or more and latest year not lower | 0 to 10% | Below 0, or latest year lower | |
| Profit | Profit all 3 years, latest not lower | Profit all 3, latest lower | A loss in an earlier year | Loss in the latest year |
| Cash from the business | Positive in 2+ years and totals 70% or more of total profit | Positive in 2+ years, 40 to 70% | Positive in fewer than 2 years, or under 40% | |
| Debt against net worth | 1 or less | Over 1, up to 2 | Over 2 | Net worth zero or negative |
| Return on net worth (latest) | 15% or more | 8 to 15% | Under 8% | |
| Price against similar companies (price-to-earnings) | Not above their average | Up to 1.25 times | Over 1.25 times, or no earnings | |
| Existing owners selling (share of the issue) | 25% or less | Over 25 to 60% | Over 60% | |
| Promoters' holding after the issue | 50% or more | 35 to 50% | Under 35% | |
| Money for general or unnamed use (share of new money) | 25% or less | Over 25 to 35% | Over 35% | |
| Largest 10 customers (share of sales) | 40% or less | Over 40 to 60% | Over 60% | |
| Money in legal and tax cases against net worth | 10% or less | Over 10 to 25% | Over 25% | |
| Auditor's report | Clean | Draws attention to a matter | | Qualified opinion or doubt the business can continue |
| Criminal cases against promoters or directors | None | | | Any |
| Wilful defaulter, or barred by SEBI | No | | | Yes |

Debt and cash checks do not suit banks and lenders: for them they are marked "does not apply", and the report says a
lender needs other checks that are **not built**.

## 4. The result, in this order
1. **Serious concerns:** any serious mark.
2. **Not enough information:** any of profit, cash (unless it does not apply), price, auditor, criminal cases or wilful
   defaulter is unknown, or fewer than 10 checks could be done (8 for a lender).
3. **Mostly negative:** 3 or more concerns.
4. **Mostly positive:** no concern, and at least 6 in 10 of the checks done are good.
5. **Mixed:** everything else.

## 5. Not covered
Management quality, industry outlook, honesty of the accounts, related-company dealings, pledged shares, subscription
figures, market mood, and anything not in the prospectus. The report repeats this.

## 6. The 100-point scorecard and the five ratings (asked by the owner, 2 Dec 2026)
Code: `ipo_analysis/ipo_scorecard.py`. Each IPO gets `data/ipo/<company>/scorecard.toml` (IPO Analysis, choice 3,
makes an empty one). Opening the dashboard rates every card again and the **New IPOs** screen shows the rating, APPLY
or AVOID, pros and cons, red flags, and every score with its note and source.

**Points (100):** Business quality 15, Financial performance 15, Profitability and cash flow 15, Valuation 15,
Industry and growth 10, Management and governance 10, IPO structure 5, Competitive advantage 5, Demand and GMP 5,
Market and liquidity 5. The 50 metrics and their points are the owner's framework. **A score without a source counts
as not scored.**

| Total | Rating | Decision |
|---|---|---|
| 80 or more | Excellent | APPLY |
| 70 to 79 | Very Good | APPLY |
| 60 to 69 | Good | APPLY |
| 45 to 59 | Average | AVOID |
| under 45 | Worst | AVOID |

**Added to the owner's framework (proposals):**
1. **Red flags**, not points. Critical (loss in the latest year, net worth zero or below, qualified audit or going-concern
   doubt, criminal case or SEBI action, wilful defaulter) makes the rating Worst. Each major flag (customer
   concentration, negative operating cash flow, promoter pledge, heavy OFS, profit jump before the IPO, P/E over 1.5
   times peers, large related-party dealings, cheap pre-IPO allotment, lead manager's poor record, anchors linked to the
   issue, receivables over 120 days) lowers the rating one step.
2. **Fundamentals gate:** if Financial performance plus Profitability and cash flow earn under half their 30 points, the
   rating cannot be above Average.
3. **Missing scores:** final only when 85 or more points are scored. Below that, missing points are tried at zero and
   at full marks. If both give the same decision, it is shown as **Provisional**; if not, **Not rated** and AVOID.
4. Two reading-only views for the objective: long-term (business, financials, profitability, valuation, industry,
   management, competitive groups) and listing gain (valuation, IPO structure, demand, market groups).

**Not tested on past IPOs.** GMP is unofficial. The scores are judgements; the tool does not check them against the
prospectus. The tool never applies.

## 7. Live IPOs scored by Gemini (owner's decision, 2 Dec 2026; Gemini replaced ChatGPT on 3 Dec 2026)
The owner wants the New IPOs panel to show live IPOs: which are open now, which open soon (pre-apply), each one's score
and APPLY or AVOID. Claude is for building the tool; **Gemini (Google Gemini API) is the AI inside it**, as
`ARCHITECTURE.md` says. This changes section 4 of `MARKET_SECTIONS_PLAN.md` ("AI decides nothing") for IPOs only.

- `ipo_analysis/live_ipos.py` asks Gemini, with Google Search on authorised sites only, for open, coming (`days_ahead`) and just-closed IPOs, then
  has it draft each one's 100-point scorecard with a note and source per score. Settings: `config/ipo_live.toml`.
  The key goes in `.env` as `GEMINI_API_KEY=...`, never in a settings file.
- Gemini's answer is untrusted: unknown fields are dropped, scores outside their limits or without an authorised
  source (`config/authorised_sources.toml`, really read by Google Search) count as
  not scored, unknown red-flag names are shown and not counted. Rating and decision are worked out by code (section 6).
- Every Gemini card is labelled **"Gemini draft"** on the screen. A `scorecard.toml` made by the owner (or with
  Claude) always wins and costs no request.
- The dashboard refreshes when the saved list is older than `refresh_hours`, or when the owner presses **Refresh live
  IPOs**. Open IPOs are rescored after `rescore_open_hours` (subscription changes). Cost guards: at most
  `most_scored_per_refresh` drafts per refresh and `stop_at_requests_per_day` requests a day. Set a spending limit in
  the Google billing account too.
- Sources: Gemini may use only the authorised sites (NSE, BSE, SEBI and other official sites, the RHP, and the
  listed major press). GMP is not on an authorised site, so it is left unscored. The tool itself does not collect from those sites.
  The facts can still be wrong: check the sources before applying. The tool never applies.

## 8. Live IPOs from saved ipoindex pages, scored by code (owner's decision, 2 Dec 2026)
No OpenAI key could be bought, so section 7 was put on hold (its code stays; since 3 Dec 2026 it runs on Gemini through **Refresh Live IPOs.bat**). The owner chose ipoindex.in as the source.
**ipoindex's terms of use forbid automated scraping without their written permission**, so:
- The owner saves the pages in Chrome (Ctrl+S, "Webpage, HTML Only") into `data/ipo/inbox`: the home page (all open
  and coming IPOs) and each IPO's own page. **Save IPO Pages.bat** opens both. Refresh on the New IPOs screen (or
  opening the dashboard) reads them: `ipo_analysis/ipoindex_pages.py` reads, `auto_score.py` scores,
  `refresh_ipos.py` runs it all. Pages older than `keep_pages_days` and listed IPOs are left out.
- Automatic fetching is built but OFF. It runs only when `config/ipo_sources.toml` has `ipoindex_auto_fetch = true`
  AND records where the written permission is kept. It reads only ipoindex.in, slowly.
- **Code-rule scores (proposals, not tested on past IPOs):** about 40 of the 100 points can come from a saved page:
  growth, margins, latest part-year, ROE, ROCE, debt, P/E level (no peers), PEG, P/B, OFS share, use of money,
  customer concentration, subscription (only from the closing day: QIBs bid last), unofficial GMP, issue size.
  The page's own risk list raises flags for negative cash flows and heavy working capital.
- **Quick rating:** when fewer than 85 points are scored and the missing points could change the decision, but at
  least 30 are scored, the rating uses the share of scored points earned (as if out of 100), with the same red flags
  and fundamentals gate. It is shown as **Quick**. Under 30 points: **Not rated**, which counts as AVOID.
- The owner's `scorecard.toml` always wins; code-rule scores only fill the metrics it leaves empty (marked
  "[from saved page]"). The site's figures are not checked against the prospectus.
