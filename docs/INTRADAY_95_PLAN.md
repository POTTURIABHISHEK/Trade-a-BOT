# In-day day-nature check: loop to 95%, plan

Written 1 Dec 2026 **before** any result. Follows the `docs/PREOPEN_90_LOOP_LOG.md` findings (before 9:15 tops out near 55%). The owner asked for 95% and said any change may be made.

## The change of question

The check no longer has to name every day before the open. During the day, every 15 minutes, it either says **"not sure yet"** or makes **one final call** (bullish / bearish / sideways). Once made, a call is never changed. A day with no call by 15:15 counts as "no call".

**Answer (unchanged from the scorecard):** official NIFTY close vs the previous close; ±0.25% band.

**Prices used during the day:** a NIFTY copy built from 48 large NIFTY shares' 15-minute prices (`tools/intraday_nifty_copy.py`; weights learned only from the 250 earlier days). Check done first: the copy's day label equals NIFTY's on 92.3% of days, corr 0.988. NIFTYBEES alone: 90.1%. Plus everything the pre-open check knew (gap, VIX, recent range).

A call at checkpoint T may use only bars that **ended** by T.

## Scoring

- **Development:** Oct 2022 to Dec 2024, walk forward in half-year blocks (each block predicted by a model trained only on earlier days; first block starts after 120 days).
- One setting, the **confidence level**, is then chosen on the development predictions: the lowest level whose first calls are 95% or more right.
- **Final:** the chosen round, trained on all development days, scored **once** on Jan 2025 to 26 Nov 2026. (This re-uses 2025-26 for a new question, as the owner allowed "any change". It has not been seen for this question.)

**Pass:** 95%+ of calls right in the final check, with calls on at least 30% of days.

**Reported for every round:** share right; share of days called by 10:15, 11:15, 12:15, 13:15, 14:15, 15:15; the average call time.

**Loop rules:** one change per round, logged in `docs/INTRADAY_95_LOOP_LOG.md`. Goal per round: the most days called at 95%+, then the earliest. Stop after three rounds in a row adding less than 1 point of days called.

**Edge cases scored each round:** NIFTY close within 0.1% of the ±0.25% line (hardest, also where the copy is least exact), gap 1%+, VIX above 20 the day before, Mondays, Tuesdays and Thursdays (expiry days in these years), half the shares missing for some bars.

## Part C: trading after the call

The day-nature call says where NIFTY will **close vs yesterday**, not that price will move further after the call. Trading it is a separate test:
- NIFTYBEES 15-minute; enter at the call time in its direction (sideways: no trade); exit at target, stop or 15:15.
- Grid fixed now: target 0.1 / 0.2 / 0.3 / 0.5%; stop 0.25 / 0.5 / 1.0% / none; slippage 0.05% each side; Kotak charges as `config/orb_test.toml`; Rs 60,000, no leverage.
- Pass: 90%+ won **and** profit **and** 30+ trades in 2025-26; settings chosen on development only.
