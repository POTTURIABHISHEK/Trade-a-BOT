# Bearish-day strategy: loop to 95% win rate, plan

Written 1 Dec 2026, **before** any result. Owner asked (1 Dec): "test for bearish day as well, back test the strategy,
95% win rate, run in a loop". Same pass rule and choices as `docs/BULLISH_95_PLAN.md` (owner's choices of 1 Dec):
all three families; premiums estimated from VIX; any bearish-call day may trade; pass = 95%+ trades won **and** total
profit after charges **and** worst loss checked against the risk limit.

## Context

- Bearish call = in-day check round C0 (`docs/INTRADAY_95_FINAL.md`), call = -1: first 15-minute checkpoint where NIFTY
  is far enough below the previous close. 2025-26: 149 bearish calls, 91% right (bullish 96%).
- Bullish result (`docs/BULLISH_95_RESULT.md`): 95% reached only by naked put selling, and the bullish call added only
  1-3 points over selling the same put every day. The same control is run here.
- Risk limit (`config/risk_limits.toml`): Rs 300 per trade, Rs 900 per day, capital Rs 60,000. **Any NIFTY option
  spread can lose more than Rs 300.** Reported, not hidden.

## Families (mirror of the bullish plan)

**A. Bear call spread (NIFTY weekly options).** At the call time sell a call `d`% above NIFTY (rounded up to a 50-point
strike) and buy a call `w` points higher. d = 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0%; w = 50, 100, 200 points.
Expiry = nearest NIFTY expiry on or after the call day.
**B. Naked call sell.** As A without the bought call. Margin far above Rs 60,000; reported for comparison.
**C. Short-sell one share intraday** of the 48 large NIFTY shares at the call time: the weakest so far, the strongest
so far, or the middle one; target 0.2 / 0.3 / 0.5 / 1.0% fall; stop 0.5 / 1.0 / 2.0% rise / none; exit 15:15.

d = 2.5 and 3.0% are added versus the bullish grid (decided now, before results) because NIFTY's up-drift makes far
calls the natural place to look.

**Exits for A and B:** E1 hold to expiry (value = max(NIFTY close - strike, 0)); E2 close at 15:15 the same day;
E3 hold, but close at the day's real end-of-day call price if NIFTY closes above the sold strike before expiry.

## Option prices

- Entry (and E2 exit): Black-Scholes call price. Volatility = that day's India VIX close x a ratio by distance above
  NIFTY, **learned from real NIFTY weekly call closes, 2022-2024 only** (1-5 trading days to expiry, traded contracts).
  The estimate's error against real closes is reported.
- E1 exact at expiry; E3 real saved end-of-day call close (estimate if missing).
- Fills 1 point worse per leg (sensitivity 2 points); lot 65; charges as the bullish plan. Volatility x0.8 / x1.2
  sensitivity on the chosen setting.

## Scoring and loop

- Development: Oct 2022-Dec 2024 bearish calls (walk-forward). Final: 2025 - 26 Nov 2026, **once** (2025-26 has not
  been used for this question).
- Win = result after all charges above zero. **Pass:** 95%+ won, profit, 30+ trades in the final check.
- Rounds (each logged in `docs/BEARISH_95_LOOP_LOG.md`):
  F1 every bearish call; F2 expiry within 2 trading days; F3 previous VIX 18 or less; F4 strong calls (NIFTY -1.0% or
  lower); F5 calls at 14:00 or later; F6 calls before 12:00; F7 expiry within 2 days and VIX 18 or less.
- Choice per family on development only: passing first, then highest win rate among profitable (30+ trades), then profit.
- Control: the chosen A/B setting entered at 13:00 on **every** day (no call), dev and final, to see what the call adds.
- Also reported: most positions open at once, worst trade against Rs 300 / Rs 900.

## Round 2 (added 1 Dec 2026, after round 1 and the share loop, before any round 2 result)

Owner (1 Dec): get the same results on the bearish side as the bullish side, with loop and context engineering.
Round 2 mirrors bullish round 2 (`docs/BULLISH_95_PLAN.md`, Round 2) exactly, on calls. Same win and pass rules.

**Bear call spread, round 2**
- S1 wide protection: sold call 1.5 / 2.0 / 2.5 / 3.0% above NIFTY (rounded up to 50 points); bought call
  300 / 500 / 800 points higher; exits E1 and E3. (Max loss per lot = points x 65: Rs 19,500 / 32,500 / 52,000.)
- S2 = S1 with **one position at a time** (a call is skipped while a spread is open).
- S3 = S2, and skip a trade whose estimated credit after charges is below Rs 300.
- Filters: F1 every bearish call, F2 expiry within 2 trading days, F3 VIX 18 or less.
- Choice on development only: pass (95%+, profit, 30+ trades) and highest profit; else highest win rate among profitable.

**Share shorting:** not re-run. `docs/BEARISH_SHARE_LOOP.md` already ran 7 entry rounds (best 58% on 2025-26) and
round 1 tested 48 x targets x stops; more share rounds would fit the same days.

**Final check:** the chosen setting is scored on 2025-26. This is the **second** look at 2025-26 for bearish options,
so a pass there is weaker evidence. Also reported: premiums 20% lower, 2 points per fill, and (information only) the
best development settings on 2025-26. Whatever the result, the chosen setting(s) go into the situation check
(`tools/situation_check.py`) as status "tested" for paper recording; live paper days decide before any real money.

## Round 3 (added 1 Dec 2026, after round 2 failed: 0 of 216 passed development; before any round 3 result)

Idea (from `docs/BEARISH_SHARE_LOOP.md`: waiting for a bounce raised the win rate): after the bearish call, do not
sell at once; sell the bear call spread at the first later 15-minute checkpoint (up to 14:30) where NIFTY has bounced
**0.2 / 0.3 / 0.5%** above its level at the call but is still below the previous close. No bounce: no trade.
Grid: sold call 1.5 / 2.0 / 2.5 / 3.0% above the bounce level, bought 300 / 500 / 800 higher, E1, modes S2 and S3,
filter F1 only (fewer settings: less room to fit). Choice and pass rules as round 2. 2025-26 is then a **third**
look for bearish options: information only, whatever it shows. Stop rule: if round 3 adds nothing on development,
the loop stops (round 1, round 2, round 3 and the share loop all failed).

## Round 4: new goal, profit with a capped loss (added 1 Dec 2026, before any round 4 result)

Owner's answers (1 Dec, after rounds 1-3): rounds 1-3 won ~90% but lost money (average loss ~14x the average win).
New pass rule for bearish days: **total profit after charges, worst single trade no worse than Rs -5,000 (one lot),
75%+ trades won, 30+ trades.** Allowed: bear call spread with early exit, buying a put, bear put spread, share
shorting with a stop. (Rs 5,000 is above `config/risk_limits.toml`'s Rs 300; the owner chose it for this test; the
risk file is not changed.)

**Loss cap built into every option trade:** a trade is taken only if its largest possible loss (spread width x 65 -
net credit, or the debit paid + charges) is Rs 5,000 or less. So no trade can lose more than Rs 5,000 at expiry.

**A. Bear call spread + early exit.** Sold call 0.5 / 0.75 / 1.0 / 1.5% above NIFTY, bought call 50 / 100 points
higher. Exits: E1 hold to expiry; E2 close 15:15 the same day; **E4 close at that day's real end-of-day prices on the
first later close where NIFTY is above the call day's previous close** (the bearish view has broken), else expiry.
**B. Buy a put (debit).** Strike at NIFTY (rounded down to 50), 0.5% below or 1.0% below. Exits: X1 sell 15:15 the same
day; X2 sell at the next trading day's real end-of-day put close; X3 hold to expiry.
**C. Bear put spread (debit).** Buy the put at NIFTY or 0.5% below; sell a put 100 / 200 points lower. Exits X1-X3.
**D. Share shorting with a stop:** not re-run; judged on the recorded results under the new rule
(`docs/BEARISH_SHARE_LOOP.md`: best 78% / Rs +2,615 development, 58% / Rs -8,264 on 2025-26).

Prices as before (Black-Scholes from VIX; later end-of-day exits use real saved closes, estimate if missing);
1 point per fill; charges as before; lot 65. Filters F1 every call, F2 expiry within 2 trading days, F3 VIX 18 or less.
Choice per family on development only: pass, then highest profit; else highest profit among settings with worst
loss within Rs 5,000. 2025-26 is a **third look** for bearish options: reported per family with premiums x0.8 / x1.2
and 2 points per fill; live paper days decide. A family that passes on 2025-26 becomes a situation card (status
"tested") in `tools/situation_check.py`.
