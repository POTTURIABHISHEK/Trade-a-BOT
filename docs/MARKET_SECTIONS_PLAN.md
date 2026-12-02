# Five market sections: plan (30 Nov 2026)

**Status: APPROVED by the owner on 30 Nov 2026**, with these choices: the short-term, long-term and IPO sections give information only at first; long term covers shares first (index funds and ETFs later); IPOs cover main-board issues first (SME later). Approval of this plan does not approve a paid data source, a rule or any trading.

The owner asked for: intraday, F&O, short term, long term, and new IPOs with analysis.

## 1. Where each section stands

| Section | What exists today | What the owner would see today |
|---|---|---|
| Intraday | Research tests, rule matching, risk and pretend-broker foundations | No real suggestions. No strategy has passed |
| F&O | Daily-data research; a Kotak data check not yet run | No F&O screen. Nothing judged tradable |
| Short term (days to weeks) | Saved NSE daily files only | Nothing |
| Long term (months to years) | **Information screen built 1 Dec 2026** (`LONG_TERM_PLAN.md`) | Every share: returns beside NIFTY, year by year, dividends 2016-2024, largest fall. No suggestions |
| IPO | Nothing | Nothing |

## 2. Two kinds of output (never mixed)

| Kind | Meaning | When allowed |
|---|---|---|
| **Information** | Facts and measurements, each with its source and date. No buy or sell advice | Once its data is checked |
| **Suggestion** | Buy, sell or apply, with the reason and the risk | Only from a written rule that passed its test and paper period, with the owner's approval |

Every section shows its state on screen: Not built, Information only, Testing, or Approved. An unknown figure is shown as unknown, never filled in.

## 3. What each section would contain

| Section | First screen (information) | Later, only if a rule passes | Data still needed |
|---|---|---|---|
| Intraday | Today's market condition; shares with unusual volume or movement; why no trade | Entry, stop, exit, size | Live prices |
| F&O | Index option prices, expiry dates, cost and largest possible loss of a position | Option buying within the money limits | 1-minute option prices, live buy and sell prices |
| Short term | Shares with strong or weak trend, volume change, recent range | Entry, stop, holding limit | Splits and bonuses record; company results dates |
| Long term | Company page: price history, results, debt, profit, ownership | A written selection and review rule | Company financial figures and filings; splits, bonuses, dividends |
| IPO | Open and coming issues: dates, price band, lot, money needed, issue split, subscription figures, prospectus facts and risks; after listing, price against issue price | A written apply or skip rule, only if past IPOs support it | A dated list of past and current IPOs with issue prices, subscription and prospectus facts |

## 4. IPO analysis
**Change by the owner, 30 Nov 2026:** IPO reports end in APPLY or DENY before any test on past IPOs, and must say the
rule is untested. Rules: `IPO_ANALYSIS_PLAN.md`. The last line of this section no longer applies to IPOs.
- Each fact links to its source (the exchange, SEBI or the company's prospectus), after that source's terms are checked.
- Code works out the figures. AI may summarise the prospectus; its summary is labelled and decides nothing.
- Unofficial "grey market premium" figures are not used: they cannot be verified.
- No promise of allotment or listing gain.
- The owner applies. The tool never applies for an IPO.
- A rule is tested on past IPOs, including those that fell, before any "apply" or "skip" is shown.

## 5. Money rules
The approved rules are written for intraday: nothing is held overnight. Holding shares for days or years needs **separate rules** before any suggestion:
- how much of Rs 60,000 each section may use (the same rupee is never counted twice);
- largest loss per holding and in total, allowing for a price that opens far past the stop;
- delivery charges and taxes, confirmed from Kotak.

Borrowed money stays off.

## 6. Testing rules (same as before)
- Rules and pass marks are written before results.
- Every version tried is counted and reported.
- 2025 and 2026 stay unused until a rule earns that final check.
- Past results are shown with monthly ROI, yearly ROI and win rate, after costs, with the largest fall, beside what simply holding the NIFTY index did.
- Short and long term tests need the splits and bonuses record first, or the results can be wrong.
- Tests include shares that were later delisted.

## 7. Data already saved
NSE official daily files: 2,702 files, 1 Jan 2016 to 27 Nov 2026, with symbol, series, ISIN, prices, previous close, quantity and value. They are **not shown to be adjusted** for splits or bonuses. They hold no company financial figures and no IPO issue facts.

## 8. Proposed build order
| Step | Work | Why this order |
|---|---|---|
| 1 | Dashboard menu for all five sections, each showing its true state | Visible quickly, no new data needed |
| 2 | Choose permitted sources for IPO facts, company figures, and splits and bonuses | Steps 3 to 5 depend on it |
| 3 | IPO information screen | New area asked for; shows facts without needing a passed strategy |
| 4 | Short term information screen, then its first written test | Uses saved daily prices once splits are handled |
| 5 | Long term company screen | Needs the most new data |
| 6 | F&O information screen | After the Kotak data check shows what is available |

Intraday information needs live prices, so it follows Kotak live access. No finish dates are promised.

## 9. Still open
1. Money rules for each section, before any suggestion in it.
2. The data budget of Rs 500 a month may not cover company or IPO data. Free permitted sources are checked first; any paid source needs approval.
