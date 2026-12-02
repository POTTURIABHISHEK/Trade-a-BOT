# Situations on real prices: loop plan

Written 1 Dec 2026, **before** any result. Owner (1 Dec): "we need to be clear on the remaining strategies as well; run
loop engineering and context engineering so that we can have multiple situations attached". Owner's standing rules:
never attach an unclear strategy; bearish trades capped at Rs 5,000 loss per lot.

## Why a new loop

Earlier loops priced entries with estimates (Black-Scholes from VIX). With **real** end-of-day prices the two
bull put spreads and the capped bear call spread lost money (`docs/REAL_PRICE_CHECK.md`). So every setting here is
priced with **real saved end-of-day option closes only** (traded contracts; no real price = no trade, counted).

## Trade model (same for every family)

- Day: an in-day call day (round C0): bullish, bearish or sideways. Development = walk-forward calls Apr 2023-Dec 2024
  (142 bullish, 98 bearish, 68 sideways); final = 2025 - 25 Nov 2026 (156 / 149 / 64).
- Entry at that day's real closing prices (live: enter between 15:00 and 15:25, after the call), strike set from
  NIFTY's close and rounded to 50 points away from NIFTY. Fills 1 point worse per leg; also checked at 2 points.
- Expiry: the nearest NIFTY expiry after the day. On an expiry day either **skip** or use the **next** expiry (both
  tried). Held to expiry, settled exactly at NIFTY's close (charges as before; STT 0.125% on an exercised bought leg).
- One position at a time per situation: tried yes / no. Minimum credit after charges Rs 300: tried yes / no (credit
  families only).
- Filters: every call, or previous-day VIX 18 or less.

## Families (each can become one situation)

| Family | Day | Trade | Grid |
|---|---|---|---|
| P1 | bullish | naked put sell | 1.0 / 1.5 / 2.0 / 2.5 / 3.0% below |
| P2 | bullish | bull put spread (capped) | same, bought put 100 / 200 / 300 / 500 / 800 lower |
| C1 | bearish | naked call sell | 1.0-3.0% above (reported; uncapped, so it cannot pass the Rs 5,000 cap) |
| C2 | bearish | bear call spread (capped) | same, bought call 50 / 100 / 200 / 300 / 500 higher |
| D1 | bearish | buy a put / bear put spread | put at NIFTY / 0.5 / 1.0% below; sold put none / 100 / 200 lower |
| S1 | sideways | short strangle (naked both sides) | both sold 1.0-3.0% away |
| S2 | sideways | iron condor (capped) | same, each side protected 100 / 200 / 300 / 500 points further out |

## Pass rule ("clear")

In development **and then** in the final period: 30+ trades, total profit after charges at 1 point **and** at 2 points
per fill, profit factor (rupees won / rupees lost) 1.2 or more. Bearish families: worst trade Rs -5,000 or better.
Win rate is reported, not required.

## Loop and choice

- Each family: settings chosen on development only - among those passing development, the highest profit at
  2 points per fill. That one setting is scored once on the final period. No other setting of that family is
  looked at on the final period.
- A family whose choice passes the final period becomes a situation card with `real_price_clear = true` (status
  "tested"; the owner decides paper/approval). A family that fails is reported and not attached.
- Stop: one pass of the grid per family. If a family fails, no second round on the same days.
- 2025-26 has been seen before for estimated-price questions and for 5 card settings at real prices; it has not been
  used to choose any setting in this grid. That is stated beside every final result.

## Round 2: managed exits for the bearish situation (added 1 Dec 2026, before any round 2 result)

Owner (1 Dec): accept the bearish call spread's worst case (about Rs -31,000), but first loop to reduce the loss and
improve the gain, then attach it. Base: C2 bear call spread, chosen in round 1 (2.0% above, 500 points, expiry day:
next, one at a time, every bearish call).

Changes tried (each checked at every later day's close with REAL end-of-day prices of both legs; exit = buy back the
sold call at real close + 1 point, sell the bought call at real close - 1 point, with charges; a day without a real
price for a leg is not checked and is counted):
- **Stop:** none; NIFTY closes above the sold strike; NIFTY closes within 0.5% of the sold strike; spread value
  reaches 2x or 3x the entry credit.
- **Take profit:** none; spread value at or below 50% or 25% of the entry credit (50% / 75% of the credit kept).
- **Shape:** sold 2.0 / 2.5% above; bought 300 / 500 points higher (neighbours of the base only).
- Development (Apr 2023-2024) chooses: among settings passing the clear rule (bearish worst-trade cap lifted to the
  owner's new limit, Rs 31,500), the highest **profit at 2 points per fill divided by the worst loss**; ties: higher
  profit. Scored once on 2025-26 (second look at C2's final period: stated). Attached if clear on 2025-26 and its
  2025-26 worst loss is no worse than the base's (Rs -31,202); else the base is attached.

## Round 3: learn the exit rule where big losses exist (added 1 Dec 2026, after round 2, before any round 3 result)

Round 2 could not learn a stop: the bearish spread's development trades (Apr 2023-2024) had no big loss (worst
Rs -2,837), so it picked a lucky setting that then lost on 2025-26. Round 3 learns the exit rule on a set that
contains rallies: the base spread (2.0% above, 500 points) entered at the close of **every trading day, Jan 2022-Dec
2024**, one at a time (no in-day call needed; real prices only). Rules: the 5 stops x 3 take-profits of round 2.
**Choice:** the highest profit at 2 points per fill among rules whose worst trade is at least 25% smaller than the
no-rule worst; if none, no rule. That rule is then applied, unchanged, to the bearish-call situation: development
calls and 2025-26 (third look at this family: stated). Attached with the rule if, on 2025-26, it is clear and both
its worst loss and its profit at 2 points are at least as good as the base's; else the base is attached as is.

## Round 4: sideways days (added 1 Dec 2026, before any round 4 result)

Owner (1 Dec): handle sideways days with the same loop method and attach the best clear strategy. Round 1 on sideways
days: short strangle 2% away 94% won but lost at 2 points per fill; iron condor lost. A sideways call can only be
made at the 15:15 checkpoint, so entry at the close (real end-of-day prices) matches live use. Days: sideways calls,
development Apr 2023-2024 (68), final 2025-26 (64). Real prices only, as round 1.

Grid (fixed now):
- **SP** put sell: 1.0 / 1.5 / 2.0% below; bought put none / 300 / 800 lower (NIFTY's up-drift: the put side).
- **SC** call sell: 1.0 / 1.5 / 2.0% above; bought call none / 300 / 800 higher.
- **SS** uneven strangle: put 1.0 / 1.5 / 2.0% below with call 1.5 / 2.0 / 2.5 / 3.0% above; both legs naked, or each
  protected 500 points further out.
- Exits: **E1** hold to expiry; **N1** close at the next trading day's real closing prices (one night of time decay;
  if that day is the expiry day, settle at expiry).
- Filters: every sideways call; previous VIX 15 or less; expiry within 2 trading days.
- Entry variants as before (expiry day skip / next x one at a time no / yes).

**Clear (development, then final once):** round 1's rule (30+ trades, profit at 1 and 2 points per fill, profit
factor 1.2+) **and** all four entry variants profitable at 1 point (the robustness rule). Choice: among settings
clear on development, the highest profit at 2 points (variant: skip / every call, as the bullish cards). Scored once
on 2025-26; attached (status "tested", `real_price_clear = true`) only if clear and robust there. Stop: one pass.

## Round 5: sideways, stricter choice (added 1 Dec 2026, after round 4 failed, before any round 5 result)

Round 4's choice used the "expiry within 2 days" filter: 33 development trades, then a loss on 2025-26 (overfit to a
small group). Round 5 uses the same 252 settings and results, with a stricter choice: among settings clear and
robust on development, keep those with **45+ development trades** that are **profitable at 2 points in 2023 and in 2024
separately**; choose the highest profit at 2 points. 2025-26 is then a **second look** for sideways days (stated).
Attached only if clear and robust on 2025-26. **This is the last sideways round**: if it fails, sideways days stand
aside.
