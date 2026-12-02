# Judging a day: checklist (PROPOSED, 1 Dec 2026, not approved, not built)

Groups 1-15 are the owner's list. 16-20 are proposed additions. **No factor here is proven to predict a day or to make
money.** Nothing is used by a strategy until it is tested.

## 1. The double check: five checkpoints
A label is never carried forward unchanged. Each check uses only what is known at that moment, and records the time.

| Check | When | What it does |
|---|---|---|
| A. Close view | After the last session | Provisional view from finished daily data. Marked "provisional" |
| B. Morning re-check | Before the pre-open, every trading day; extra care after weekends and holidays | Lists everything that changed since the last Indian close |
| C. Pre-open and open | Pre-open result and first prices | Does the real opening gap agree with A and B? Use the exchange's current pre-open times |
| D. After the opening range | After the chosen opening window | Breadth, volume against the same time on earlier days, VWAP, opening range |
| E. Watch | During the day | Reversal, shock, halt. It can stop new trades |

**Proposed rules:** a later check may keep the view, change it to "unclear", or block new trades. It never creates
confidence from missing data. A trade uses only checks finished before its entry time.

## 2. The groups
"Past data" means saved data that could test it now. "Partly" means a simpler version only.

| # | Group | First known | Past data saved |
|---|---|---|---|
| 1 | GIFT Nifty and global cues | B | No |
| 2 | Pre-open gaps and heavyweights | C | Partly: official opening gap; no pre-open order book |
| 3 | Multi-day trend; VWAP and opening range | A; D | Yes: daily; 1-minute shares 2022-2024. **No usable intraday NIFTY index for 2022-2024** (the 15-minute `NIFTY.csv` holds NIFTYBEES fund prices there) |
| 4 | Advance/decline breadth, sector leadership | A (previous day); D, E | Yes: daily and sector indices; intraday from the downloaded shares, not the whole market |
| 5 | Time-matched volume; delivery | D; delivery only for finished days | Partly: share volume yes; delivery figures not in the saved daily files |
| 6 | India VIX, futures open interest, option walls, put/call ratio | A; live values during the day | Partly: daily VIX; daily index options with open interest 2022-2024 |
| 7 | Scheduled events and shocks | A, B; E | No event calendar or news history; large price moves can be seen |
| 8 | Stretch, daily range used up, compression | A; D, E | Yes |
| 9 | Time of day, expiry pinning | Clock; E | Yes for time; expiry dates from the options file; "pinning" needs a written definition |
| 10 | At-the-money straddle rising or decaying | D, E | No intraday option prices (daily close only) |
| 11 | CPR width, unfilled gaps, stop-hunt fake breakouts | A; E | Yes for CPR and gaps; "stop hunt" needs a definition from prices (the intention cannot be seen) |
| 12 | Equal-weight distortion; mid/small-cap rotation | A; D | Partly: daily; mid-cap and NIFTY 500 indices; share weights by date not saved |
| 13 | Order-book depth, F&O ban, ASM/GSM, MSCI flows | A, B; live depth | No |
| 14 | Government bond yields, domestic liquidity, gold and metals | A, B | Partly: gold fund and metal sector prices; no yields |
| 15 | Extreme FII long/short positions | Next morning at the earliest, after publication | No |
| 16 | **Added: closed-market carry-over** (owner's weekend point) | B | Partly: weekend and holiday flags and the opening gap; no news history |
| 17 | **Added: each share's own events** (results, board meeting, split/bonus/dividend date, price band, large block or bulk deals, pledged shares, liquidity) | A, B | Partly: corporate actions 2016-2024 loaded (see `CORPORATE_ACTIONS_CHECK.md`); the rest no |
| 18 | **Added: data health** | Every check | To build into each input |
| 19 | **Added: rules that changed over time** (expiry days, lot sizes, session times, charges) | A | No dated record yet. A past test must use that date's rules |
| 20 | **Added: make sure group 1 names** the US session, Asian markets, crude oil, dollar-rupee, US bond yields; and in group 7, index rebalancing, budget, election and central-bank days | A, B | No (dates could be collected) |

## 3. Weekends and holidays (group 16)
At check B, review everything since the last Indian close: markets abroad that closed after India (for Friday this
includes the US Friday session), company results and announcements released while closed (some on Saturdays),
government, regulator and central-bank decisions, world events, crude oil and currency when they trade again, and the
newest GIFT Nifty price. Each item records when it was published and when we first saw it. Old news already reflected
in the previous close is not counted again.

**What saved NIFTY prices show** (opening gap against the previous close; description only, no news and no strategy;
index opening prices were not checked against NSE's own index files):

| Since the last session | 2017-2021 days | Gap 0.5%+ | Gap 1%+ | 2022-2024 days | Gap 0.5%+ | Gap 1%+ |
|---|---|---|---|---|---|---|
| One night | 942 | 23% | 5% | 557 | 24% | 4% |
| Normal weekend | 226 | 34% | 11% | 140 | 25% | 11% |
| A weekday holiday | 68 | 37% | 15% | 42 | 36% | 14% |

Large gaps were more frequent after longer closures. After a gap of 0.5% or more, the day then moved the same way
in 41 of 76 (2017-2021) and 20 of 35 (2022-2024) weekend cases: **too close to half, and too few, to tell direction.**

## 4. Data health (group 18)
Every input carries: source, time published, time seen, how old it may be. Missing or old means **unknown**, and
unknown is never true. Important inputs are compared with a second permitted source; if they disagree, unknown.
News from many sites copying one report counts once. No source is used before its terms allow it.

## 5. How to stop the checklist fooling us
There are about 20 groups and many items. Joining them all into one day name would leave almost no past days of each
kind, and trying many mixes would find lucky ones.

1. **Stop gates first:** bad data, halt, shock or a listed major event: no new trade.
2. **One main type** (the five types, plus unclear).
3. **At most two extra confirmations per strategy.**
4. Every other factor is recorded but **not used** until it passes its own test: rules written first, one factor at a
   time, chosen on 2022-2023, checked on 2024, with a luck check. 2025-2026 stay unopened.
5. First ask "does this factor tell us anything about the rest of the day (direction or size of movement), using only
   what came before?" Only then test a trade rule. A factor about size of movement may help risk and exits even if it
   says nothing about direction.

## 6. What can start now, and what must be collected
- **Testable from saved data:** 3, 4, 8, 9 (time), 11 (CPR and gaps), 16 (flag and gap); daily versions of 6, 12, 14.
- **Needs new permitted sources:** 1, 7, 10, 13, 15, the missing parts of 2, 5, 17 and 20.
- Live-only items (order book, pre-open book, news first-seen times) may be impossible to rebuild later. Recording them
  should start as soon as a permitted source exists.
