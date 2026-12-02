# Pre-open day nature: loop to 90%, plan

Written 1 Dec 2026 **before** any model result. Owner's choices (1 Dec): the target is direction called **before 9:15**, 90% right; strategies must reach a 90% win rate **and** profit after Kotak charges; 2025-26 may be used **once** as the final check. The owner asked for a loop: keep testing and refining until 90% or until it is clear more rounds do not help.

## Part A: day nature before 9:15

**What is predicted (same as `docs/DAY_LABEL_SCORECARD.md`, unchanged):** NIFTY close against the previous close. Bullish +0.25% or more, bearish -0.25% or less, sideways between.

**What may be used:** only facts known by 9:08 IST, when NSE's pre-open auction ends:
- Earlier days: NIFTY, NIFTY 500, midcap, bank and IT indices, India VIX, all-stock breadth from NSE daily files.
- The pre-open result itself: NIFTY's opening price (gap) and the opening prices of the 200 most-traded shares of the previous day (chosen from the previous day, never from the same day).
- The calendar: weekday, days since the last session (weekend or holiday).

Today's high, low, close, VIX open and anything after 9:15 are never used. A test (`tests/unit/test_preopen_loop.py`) checks that no input changes when the day's close changes.

**How it is scored:**
1. Development: walk forward by year. Train on 2017 up to the year before, test on the next year, for test years 2018 to 2024. Score = right calls / all days in those years (no skipping).
2. Also reported: the confidence curve, i.e. accuracy when only the surest X% of days are called, and the largest share of days that can be called at 90% or better.
3. Final: the single model chosen on development is trained on 2017-2024 and scored once on 2 Jan 2025 to 27 Nov 2026. No change after that.

**Pass:** 90% or more right on **all** days in the final check. A second, lower result is reported separately and never called a pass: the largest share of days callable at 90% or more.

**Loop rules:**
- Each round changes one thing (an input group, a model or a setting), and the change and score go in `docs/PREOPEN_90_LOOP_LOG.md`.
- Models: gap-only rule, regularised logistic regression, boosted small trees (both written in numpy; no new packages).
- Stop when the development score reaches 90%, or when three rounds in a row add less than 0.5 points.
- Edge cases scored separately in every round: Monday/after-holiday days, gap under 0.1%, very large gaps (2% or more), VIX above 25, 2020, the day after a 2% NIFTY move, and rows where the saved open equals the previous close (possible bad open).

## Part B: strategies, 90% win rate and profit

Run after Part A. Instruments: NIFTYBEES 15-minute (Jul 2022 onward, the only clean index-like intraday series saved).
- Direction from Part A's call; enter at the 9:15-9:30 candle close; exit by stop, target or 15:15.
- A grid of target and stop sizes, fixed before the run; costs Rs 10 per order plus taxes and 0.03% slippage each side.
- Pass: 90% or more winning trades, **and** positive total after costs, **and** at least 30 trades, in the final 2025-26 check.
- A 90% win rate is easy with a tiny target and a wide stop. That alone is not a pass: the money test decides.

## Limits known in advance

- The 2017-2024 saved NIFTY open is from the old data provider; high/low/open were not matched to NSE's index files.
- No global market or news history is saved for these years, so overnight world moves are only seen through the gap.
- The 0.25% band is a choice. It is not changed in this loop.
