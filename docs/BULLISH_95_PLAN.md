# Bullish-day strategy: loop to 95% win rate, plan

Written 1 Dec 2026, **before** any result. Owner's choices (1 Dec): test all three families; premiums estimated from
VIX, then real quotes recorded live; any bullish-call day may trade; pass = 95%+ trades won **and** total profit after
charges **and** worst loss checked against the risk limit.

## Context: what is already known (do not re-test)

- Bullish call = in-day check round C0 (`docs/INTRADAY_95_FINAL.md`): first 15-minute checkpoint where NIFTY is far
  enough above the previous close. Calls average about 13:00 with NIFTY already +0.7% to +0.8%.
- After a bullish call, NIFTY closed **above the call price on only 53%** of days (dev 142 calls, 2025-26 156),
  but no more than 0.75% below it on 96-97%, and above the previous close on 98-99%.
- So buying wins about half the time; "NIFTY does not fall much" wins about 96%. Trading the call direction lost
  money (`docs/INTRADAY_95_STRATEGY_RESULT.md`).
- Risk limit (`config/risk_limits.toml`): Rs 300 per trade (high confidence), Rs 900 per day, capital Rs 60,000,
  no borrowed buying power. **Any NIFTY option spread can lose more than Rs 300.** Reported, not hidden.

## Families

**A. Bull put spread (NIFTY weekly options).** At the call time sell a put `d`% below NIFTY (rounded down to a 50-point
strike) and buy a put `w` points lower. d = 0.5, 0.75, 1.0, 1.5, 2.0%; w = 50, 100, 200 points. Expiry = the nearest
NIFTY expiry on or after the call day, taken from the saved option file.
**B. Naked put sell.** As A without the bought put. Margin for one lot is far above Rs 60,000; reported for comparison.
**C. Buy one share** of the 48 large NIFTY shares at the call time: the strongest so far, the weakest so far, or the
middle one; target 0.2 / 0.3 / 0.5 / 1.0%; stop 0.5 / 1.0 / 2.0% / none; exit 15:15. Stock charges as `config/orb_test.toml`, slippage 0.05%.

**Exits for A and B:** E1 hold to expiry (value = what the put is worth at NIFTY's close that day);
E2 close at 15:15 the same day; E3 hold, but close at the day's real end-of-day put price if NIFTY closes below the
sold strike before expiry.

## Option prices

- Entry (and E2 exit): Black-Scholes put price. Volatility = that day's India VIX close x a ratio by distance below
  NIFTY, **learned from real NIFTY weekly put closes, 2022-2024 only** (1-5 trading days to expiry, traded contracts).
  Time left counts trading minutes. The estimate's error against real closes is reported.
- E1 at expiry: exact (the put is worth max(strike - NIFTY close, 0)). E3: real saved end-of-day put close.
- Fills: 1 point worse per leg per order (sensitivity: 2 points). Lot size 65 for all years (assumed current size).
- Charges: Rs 10 per order; STT 0.1% of sold premium; exchange 0.03503% of premium; SEBI 0.0001%; stamp 0.003% of
  bought premium; GST 18% on brokerage, exchange and SEBI. A put expiring worthless needs no closing order; a bought
  put expiring in the money pays STT 0.125% of its value.
- Sensitivity: volatility x0.8 and x1.2 for the chosen setting.

## Scoring

- Development: Oct 2022-Dec 2024 bullish calls (walk-forward). Final: 2025 - 26 Nov 2026 calls, **once**. (2025-26 was
  used for earlier questions; it has not been used for this one.)
- A trade wins if its result after all charges is above zero.
- **Pass:** 95%+ won, total profit after charges, 30+ trades, in the final check. Worst loss and the Rs 300 / Rs 900
  limits are reported beside it.
- Loop: one change per round, logged in `docs/BULLISH_95_LOOP_LOG.md`. A setting is chosen on development only
  (pass all development checks; then highest profit). Stop when a round passes development, or three rounds add nothing.
- Edge cases each round: calls 1+ days before expiry (overnight), gap-down next day, VIX above 20, calls after 14:00.

## Round 2 (added 1 Dec 2026, after round 1 results, before any round 2 result)

Owner: push the spread (88%) and the share buy (63%) to 95%+. Same win and pass rules. New settings only:

**Spread, round 2**
- S1 wide protection: sold put 1.5 / 2.0 / 2.5% below; bought put 300 / 500 / 800 points lower; exits E1 and E3.
  (Max loss per lot = points x 65: Rs 19,500 / 32,500 / 52,000 - fits Rs 60,000 one at a time.)
- S2 = S1 with **one position at a time** (a call is skipped while a spread is open) - the only form that fits Rs 60,000.
- S3 = S2, and skip a trade whose estimated credit after charges is below Rs 300 (tiny credits lose to charges).
- Each also with filters F2 (expiry within 2 trading days) and F3 (VIX 18 or less).

**Share buy, round 2**
- P1 pullback entry: after the call, a buy order 0.3 / 0.5 / 0.75% below the share's price at the call, valid to
  14:30 (filled only if the 15-minute low goes 0.05% through it); target = back to the call price or +0.3%; exit 15:15.
- P2 most-moving share: of shares up on the day, the one with the widest high-low range so far; target 0.25 / 0.3 /
  0.4%; no stop; exit 15:15.
- P3 = P1 and P2 on NIFTYBEES-like behaviour: the share closest to its day high at the call.

**Final check:** each family's chosen round-2 setting is scored on 2025-26. This is the **second** look at 2025-26 for
these families, so a pass there is weaker evidence; live recording decides before any real money.
