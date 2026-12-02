# Situations on real prices: result

Made by `tools/situation_loop.py`; plan `docs/SITUATIONS_REAL_PLAN.md`. Real end-of-day option closes only, entry at the call day's close, held to expiry. Clear = 30+ trades, profit at 1 and 2 points per fill, profit factor 1.2+, bearish worst trade Rs -5,000 or better; in development, then once in 2025-26.

| Family | Day | Trade | Settings | Passing development | Chosen (development) | 2025-26 | Clear |
|---|---|---|---|---|---|---|---|
| P1 | bullish | naked put | 80 | 78 | naked put 1.0% below, expiry day: skip, all: 95%, Rs 134,384 | 125 trades, 91.2%, Rs 132,779 (2 pts 124,666), PF 1.76, worst -39,317 | **YES** |
| P2 | bullish | bull put spread | 400 | 251 | bull put spread 1.0% below, 800 pts, expiry day: skip, all: 93%, Rs 97,272 | 125 trades, 91.2%, Rs 70,170 (2 pts 53,996), PF 1.38, worst -39,823 | **YES** |
| C1 | bearish | naked call | 80 | 13 | naked call 2.0% above, credit Rs 300+, expiry day: next, one at a time, all: 88%, Rs 41,063 | 68 trades, 95.6%, Rs 39,064 (2 pts 34,367), PF 1.70, worst -38,114 | no |
| C2 | bearish | bear call spread | 400 | 17 | bear call spread 2.0% above, 500 pts, expiry day: next, one at a time, all: 89%, Rs 22,643 | 71 trades, 95.8%, Rs 19,308 (2 pts 11,368), PF 1.39, worst -31,202 | no |
| D1 | bearish | bought put / bear put spread | 72 | 1 | bought put / bear put spread 1.0% below, 200 pts, expiry day: skip, one at a time, vix<=18: 16%, Rs 13,912 | 65 trades, 16.9%, Rs -7,411 (2 pts -15,023), PF 0.91, worst -3,298 | no |
| S1 | sideways | short strangle | 80 | 38 | short strangle 2.0% away, expiry day: skip, all: 96%, Rs 28,521 | 50 trades, 94.0%, Rs 4,728 (2 pts -1,360), PF 1.11, worst -24,211 | no |
| S2 | sideways | iron condor | 320 | 3 | iron condor 2.0% away, 500 pts, expiry day: skip, all: 93%, Rs 11,793 | 34 trades, 91.2%, Rs -17,654 (2 pts -24,953), PF 0.61, worst -24,911 | no |

## P1 naked put (bullish days)

Settings: 80. Passing development: **78**.

Development, top passing settings:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| naked put 1.0% below, expiry day: skip, all | dev | 111 | 94.6% | 134,384 | 127,179 | 3.25 | -22,879 | 0 |
| naked put 1.0% below, credit Rs 300+, expiry day: skip, all | dev | 99 | 93.9% | 131,543 | 124,595 | 3.20 | -22,879 | 0 |
| naked put 1.0% below, expiry day: next, all | dev | 142 | 92.3% | 128,930 | 119,713 | 1.89 | -41,131 | 0 |
| naked put 1.0% below, credit Rs 300+, expiry day: next, all | dev | 130 | 91.5% | 126,089 | 117,129 | 1.87 | -41,131 | 0 |
| naked put 1.0% below, expiry day: skip, vix<=18 | dev | 104 | 94.2% | 114,449 | 107,698 | 2.91 | -22,879 | 0 |

**Chosen:** naked put 1.0% below, expiry day: skip, all

2025-26 (once):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 125 | 91.2% | 132,779 | 124,666 | 1.76 | -39,317 | 0 |

## P2 bull put spread (bullish days)

Settings: 400. Passing development: **251**.

Development, top passing settings:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| bull put spread 1.0% below, 800 pts, expiry day: skip, all | dev | 111 | 92.8% | 97,272 | 83,344 | 2.53 | -23,239 | 0 |
| bull put spread 1.0% below, 800 pts, credit Rs 300+, expiry day: skip, all | dev | 96 | 91.7% | 95,579 | 82,081 | 2.50 | -23,239 | 0 |
| bull put spread 1.0% below, 800 pts, expiry day: skip, vix<=18 | dev | 104 | 93.3% | 83,559 | 70,540 | 2.35 | -23,239 | 0 |
| bull put spread 1.0% below, 800 pts, credit Rs 300+, expiry day: skip, vix<=18 | dev | 89 | 92.1% | 81,865 | 69,277 | 2.33 | -23,239 | 0 |
| bull put spread 1.5% below, 800 pts, credit Rs 300+, expiry day: skip, all | dev | 79 | 94.9% | 70,535 | 61,962 | 3.58 | -17,446 | 0 |

**Chosen:** bull put spread 1.0% below, 800 pts, expiry day: skip, all

2025-26 (once):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 125 | 91.2% | 70,170 | 53,996 | 1.38 | -39,823 | 0 |

## C1 naked call (bearish days)

Settings: 80. Passing development: **13**.

Development, top passing settings:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| naked call 2.0% above, credit Rs 300+, expiry day: next, one at a time, all | dev | 33 | 87.9% | 41,063 | 38,341 | 6.19 | -2,494 | 0 |
| naked call 2.0% above, expiry day: skip, vix<=18 | dev | 66 | 95.5% | 29,395 | 25,581 | 6.43 | -2,314 | 0 |
| naked call 2.0% above, credit Rs 300+, expiry day: skip, vix<=18 | dev | 34 | 91.2% | 25,635 | 22,884 | 5.73 | -2,314 | 0 |
| naked call 2.0% above, credit Rs 300+, expiry day: next, one at a time, vix<=18 | dev | 32 | 87.5% | 24,303 | 21,646 | 4.07 | -2,494 | 0 |
| naked call 2.0% above, expiry day: skip, one at a time, vix<=18 | dev | 49 | 93.9% | 22,674 | 19,700 | 5.19 | -2,314 | 0 |

**Chosen:** naked call 2.0% above, credit Rs 300+, expiry day: next, one at a time, all

2025-26 (once):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 68 | 95.6% | 39,064 | 34,367 | 1.70 | -38,114 | 0 |

## C2 bear call spread (bearish days)

Settings: 400. Passing development: **17**.

Development, top passing settings:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| bear call spread 2.0% above, 500 pts, expiry day: next, one at a time, all | dev | 38 | 89.5% | 22,643 | 18,924 | 3.54 | -2,837 | 0 |
| bear call spread 2.5% above, 500 pts, expiry day: next, one at a time, all | dev | 32 | 100.0% | 19,346 | 15,425 | inf | 9 | 0 |
| bear call spread 2.0% above, 300 pts, expiry day: next, one at a time, all | dev | 37 | 89.2% | 15,293 | 11,606 | 2.63 | -3,055 | 0 |
| bear call spread 2.0% above, 500 pts, expiry day: skip, vix<=18 | dev | 44 | 93.2% | 16,471 | 11,479 | 3.71 | -2,485 | 0 |
| bear call spread 2.0% above, 500 pts, expiry day: next, one at a time, vix<=18 | dev | 37 | 89.2% | 14,338 | 10,749 | 2.61 | -2,837 | 0 |

**Chosen:** bear call spread 2.0% above, 500 pts, expiry day: next, one at a time, all

2025-26 (once):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 71 | 95.8% | 19,308 | 11,368 | 1.39 | -31,202 | 0 |

## D1 bought put / bear put spread (bearish days)

Settings: 72. Passing development: **1**.

Development, top passing settings:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| bought put / bear put spread 1.0% below, 200 pts, expiry day: skip, one at a time, vix<=18 | dev | 51 | 15.7% | 13,912 | 10,037 | 1.24 | -3,388 | 0 |

**Chosen:** bought put / bear put spread 1.0% below, 200 pts, expiry day: skip, one at a time, vix<=18

2025-26 (once):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 65 | 16.9% | -7,411 | -15,023 | 0.91 | -3,298 | 0 |

## S1 short strangle (sideways days)

Settings: 80. Passing development: **38**.

Development, top passing settings:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| short strangle 2.0% away, expiry day: skip, all | dev | 49 | 95.9% | 28,521 | 22,040 | 4.59 | -6,710 | 0 |
| short strangle 2.0% away, expiry day: next, all | dev | 62 | 93.5% | 29,742 | 21,573 | 2.18 | -10,764 | 0 |
| short strangle 2.0% away, credit Rs 300+, expiry day: skip, all | dev | 30 | 93.3% | 25,474 | 20,529 | 4.21 | -6,710 | 0 |
| short strangle 2.0% away, credit Rs 300+, expiry day: next, all | dev | 43 | 90.7% | 26,695 | 20,062 | 2.06 | -10,764 | 0 |
| short strangle 2.5% away, expiry day: next, all | dev | 58 | 96.6% | 27,644 | 19,848 | 5.19 | -5,017 | 0 |

**Chosen:** short strangle 2.0% away, expiry day: skip, all

2025-26 (once):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 50 | 94.0% | 4,728 | -1,360 | 1.11 | -24,211 | 0 |

## S2 iron condor (sideways days)

Settings: 320. Passing development: **3**.

Development, top passing settings:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| iron condor 2.0% away, 500 pts, expiry day: skip, all | dev | 30 | 93.3% | 11,793 | 5,436 | 2.33 | -7,121 | 0 |
| iron condor 2.5% away, 500 pts, expiry day: next, all | dev | 35 | 94.3% | 8,324 | 1,538 | 2.06 | -5,528 | 0 |
| iron condor 2.5% away, 500 pts, expiry day: next, vix<=18 | dev | 32 | 93.8% | 6,609 | 395 | 1.84 | -5,528 | 0 |

**Chosen:** iron condor 2.0% away, 500 pts, expiry day: skip, all

2025-26 (once):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 34 | 91.2% | -17,654 | -24,953 | 0.61 | -24,911 | 0 |


## Verdict (1 Dec 2026)

- **Clear and attached (status "tested"):** `nifty_put_sell_1pct` (P1) and `nifty_bull_put_spread_1pct_800` (P2), both
  bullish, entry 15:00-15:25, no entry on an expiry day. Confirmed again by `tools/real_price_check.py`.
  With the existing `nifty_put_sell_2pct` (paper) there are three bullish situations.
- **Bearish:** the bear call spread 2% above / 500 points made money on 2025-26 (95.8% won, Rs +19,308, profit
  factor 1.39) but its worst trade was Rs -31,202, beyond the owner's Rs 5,000 cap - **not attached**; the naked call
  likewise (worst Rs -38,114). Spreads narrow enough for the cap lost money. Bought puts: lost.
- **Sideways:** short strangle lost at 2 points per fill; iron condor lost. Not attached.
- Loop stopped: one pass per family as planned; failed families get no second round on the same days.
- Caveat: entries at end-of-day closes; live entries at 15:00-15:25 will differ by a few points. Losses, when they
  come, are Rs 25,000-40,000 for every bullish situation.

# Round 2: managed exits for the bearish call spread

Plan `docs/SITUATIONS_REAL_PLAN.md` (Round 2); `tools/situation_loop2.py`. Exits checked at each later day's close with real prices. Settings: 60. Passing development: **12**.

Development (Apr 2023-2024), best by profit at 2 points per rupee of worst loss:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| BASE: bear call spread 2.0% above, 500 pts; stop: none; take profit: none | dev | 38 | 89.5% | 22,643 | 18,924 | 3.54 | -2,837 | 0 |
| bear call spread 2.5% above, 500 pts; stop: none; take profit: none | dev | 32 | 100.0% | 19,346 | 15,425 | inf | 9 | 0 |
| bear call spread 2.5% above, 500 pts; stop: none; take profit: keep 75% of credit | dev | 39 | 82.1% | 17,943 | 12,365 | 28.30 | -406 | 0 |
| bear call spread 2.5% above, 500 pts; stop: none; take profit: keep 50% of credit | dev | 41 | 70.7% | 16,162 | 11,399 | 14.52 | -406 | 0 |
| bear call spread 2.5% above, 300 pts; stop: none; take profit: keep 75% of credit | dev | 34 | 79.4% | 12,810 | 8,604 | 14.72 | -519 | 0 |
| bear call spread 2.5% above, 300 pts; stop: none; take profit: keep 50% of credit | dev | 37 | 73.0% | 11,772 | 7,112 | 10.13 | -519 | 0 |
| bear call spread 2.0% above, 500 pts; stop: none; take profit: none | dev | 38 | 89.5% | 22,643 | 18,924 | 3.54 | -2,837 | 0 |
| bear call spread 2.0% above, 300 pts; stop: none; take profit: none | dev | 37 | 89.2% | 15,293 | 11,606 | 2.63 | -3,055 | 0 |
| bear call spread 2.0% above, 500 pts; stop: none; take profit: keep 75% of credit | dev | 44 | 86.4% | 18,403 | 12,057 | 2.37 | -6,127 | 0 |

**Chosen on development:** bear call spread 2.5% above, 500 pts; stop: none; take profit: none.

2025-26 (second look at this family):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 69 | 97.1% | -1,686 | -8,172 | 0.96 | -31,788 | 0 |
| base (round 1) | 2025-26 | 71 | 95.8% | 19,308 | 11,368 | 1.39 | -31,202 | 0 |

**Attach:** the base (round 1) setting.

# Round 3: exit rule learned on every trading day 2022-2024

Base spread entered every day (one at a time). No-rule worst Rs -22,054; a rule must keep the worst at Rs -16,540 or better.

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| bear call spread 2.0% above, 500 pts; stop: none; take profit: none | every day 2022-24 | 145 | 93.1% | 60,800 | 44,864 | 1.99 | -22,054 | 0 |
| bear call spread 2.0% above, 500 pts; stop: 2x credit; take profit: none | every day 2022-24 | 156 | 74.4% | 14,910 | -11,142 | 1.15 | -14,555 | 0 |
| bear call spread 2.0% above, 500 pts; stop: 3x credit; take profit: none | every day 2022-24 | 152 | 82.2% | 15,902 | -15,943 | 1.16 | -15,504 | 0 |
| bear call spread 2.0% above, 500 pts; stop: none; take profit: keep 75% of credit | every day 2022-24 | 173 | 84.4% | 12,526 | -16,237 | 1.11 | -14,555 | 0 |
| bear call spread 2.0% above, 500 pts; stop: above strike; take profit: none | every day 2022-24 | 149 | 88.6% | 1,773 | -18,625 | 1.02 | -14,555 | 0 |
| bear call spread 2.0% above, 500 pts; stop: within 0.5%; take profit: none | every day 2022-24 | 154 | 82.5% | -30,599 | -42,669 | 0.76 | -12,752 | 0 |
| bear call spread 2.0% above, 500 pts; stop: none; take profit: keep 50% of credit | every day 2022-24 | 198 | 77.3% | -22,749 | -44,423 | 0.84 | -22,054 | 0 |
| bear call spread 2.0% above, 500 pts; stop: 3x credit; take profit: keep 75% of credit | every day 2022-24 | 186 | 76.3% | -38,093 | -106,964 | 0.76 | -15,504 | 0 |
| bear call spread 2.0% above, 500 pts; stop: above strike; take profit: keep 50% of credit | every day 2022-24 | 205 | 74.1% | -65,231 | -108,560 | 0.62 | -12,427 | 0 |
| bear call spread 2.0% above, 500 pts; stop: above strike; take profit: keep 75% of credit | every day 2022-24 | 180 | 79.4% | -79,208 | -120,639 | 0.59 | -14,555 | 0 |
| bear call spread 2.0% above, 500 pts; stop: within 0.5%; take profit: keep 75% of credit | every day 2022-24 | 188 | 74.5% | -89,801 | -126,304 | 0.53 | -12,427 | 0 |
| bear call spread 2.0% above, 500 pts; stop: 3x credit; take profit: keep 50% of credit | every day 2022-24 | 213 | 68.5% | -63,994 | -138,788 | 0.64 | -15,504 | 0 |
| bear call spread 2.0% above, 500 pts; stop: within 0.5%; take profit: keep 50% of credit | every day 2022-24 | 217 | 70.5% | -87,440 | -140,228 | 0.53 | -12,427 | 0 |
| bear call spread 2.0% above, 500 pts; stop: 2x credit; take profit: keep 75% of credit | every day 2022-24 | 193 | 68.9% | -94,118 | -162,320 | 0.52 | -14,555 | 0 |
| bear call spread 2.0% above, 500 pts; stop: 2x credit; take profit: keep 50% of credit | every day 2022-24 | 223 | 61.9% | -111,702 | -186,239 | 0.45 | -16,456 | 0 |

**Chosen exit rule:** bear call spread 2.0% above, 500 pts; stop: 2x credit; take profit: none.

Applied to the bearish-call situation:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| with the rule | dev | 40 | 72.5% | -24,781 | -31,543 | 0.46 | -12,427 | 0 |
| base, no rule | dev | 38 | 89.5% | 22,643 | 18,924 | 3.54 | -2,837 | 0 |
| with the rule | 2025-26 | 72 | 88.9% | 43,405 | 32,995 | 2.71 | -13,146 | 0 |
| base, no rule | 2025-26 | 71 | 95.8% | 19,308 | 11,368 | 1.39 | -31,202 | 0 |

**Attach:** the base WITH the exit rule.

## Verdict, rounds 2-3 (1 Dec 2026) - read this before the "Attach" lines above

- Round 2 failed: development had no big loss to learn from; its lucky choice (2.5% above) lost on 2025-26.
- Round 3: the 2x-credit stop cut the worst loss in every set (to about Rs -13,000 to -14,500) but lost money in 2
  of 3 sets (every day 2022-24: Rs -11,142 at 2 points; bearish calls 2023-24: Rs -31,543). The round 3 attach line
  ("WITH the exit rule") followed a rule that looked only at 2025-26; that rule was incomplete. Under the owner's
  standing rule (never attach an unclear strategy: profit in both periods), **the managed version is not clear**.
- **Attached:** the base bear call spread 2.0% above / 500 points, one at a time, no stop: development Rs +22,643
  (2 pts +18,924), 2025-26 Rs +19,308 (2 pts +11,368), worst Rs -31,202 (owner accepted, 1 Dec 2026).
- The stop stays on file as an option for the owner: smaller worst loss, uncertain profit.

## Robustness check (1 Dec 2026) - the bearish spread is NOT clear

The cross-check (`tools/real_price_check.py`) disagreed with round 1 for the bear call spread 2% / 500, so every
entry-rule variant was run (real prices, held to expiry):

| Situation | Expiry day | One at a time | 2023-24 net | 2023-24 worst | 2025-26 net | 2025-26 worst |
|---|---|---|---|---|---|---|
| bear call spread 2% / 500 | next | yes | +22,643 | -2,837 | +19,308 | -31,202 |
| bear call spread 2% / 500 | next | no | -4,656 | -27,808 | +9,923 | -31,202 |
| bear call spread 2% / 500 | skip | yes | -15,270 | -27,808 | +1,513 | -31,202 |
| bear call spread 2% / 500 | skip | no | -11,337 | -27,808 | +33,875 | -31,202 |

The development profit came from one sequence that happened to skip 4 Jun 2024 (election results: crash, bearish
call, then a sharp rally; that trade lost Rs -27,808). **Not clear: detached** to `strategies/not_clear/`.

The three attached bullish situations passed the same check: **all 12 variants profitable in both periods**
(put 2%: 2023-24 Rs +69,713 to +86,471, 2025-26 +26,531 to +113,194; put 1%: +89,541 to +134,384 / +58,958 to
+169,307; spread 1% / 800: +62,553 to +97,272 / +10,952 to +72,596).

**Clear rule, from now on:** a setting is clear only if all four entry-rule variants (expiry day skip / next x one at
a time yes / no) are profitable in both periods, in addition to the earlier rule.

# Round 4: sideways days

Plan `docs/SITUATIONS_REAL_PLAN.md` (Round 4); `tools/sideways_loop.py`. Settings: 252. Clear and robust on development: **54**.

Development (Apr 2023-2024), top by profit at 2 points (base variant: expiry day skip, every call):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| put sell 1.0% below, E1, expiry<=2 | dev | 33 | 97.0% | 28,884 | 26,742 | 80.01 | -366 | 0 |
| strangle put 2.0% / call 2.0%, E1, all | dev | 49 | 95.9% | 28,521 | 22,040 | 4.59 | -6,710 | 0 |
| put sell 1.0% below, N1, all | dev | 55 | 87.3% | 27,600 | 21,104 | 4.58 | -3,912 | 0 |
| put sell 1.0% below, 800 pts protection, E1, expiry<=2 | dev | 32 | 96.9% | 23,251 | 19,124 | 36.22 | -660 | 0 |
| strangle put 1.0% / call 1.5%, N1, all | dev | 54 | 83.3% | 31,709 | 18,913 | 6.12 | -3,528 | 0 |
| put sell 1.0% below, N1, expiry<=2 | dev | 33 | 93.9% | 20,343 | 16,706 | 68.04 | -279 | 0 |
| strangle put 1.0% / call 2.0%, N1, all | dev | 50 | 82.0% | 27,095 | 16,225 | 4.90 | -3,832 | 0 |
| strangle put 2.0% / call 2.5%, E1, all | dev | 45 | 97.8% | 23,566 | 15,420 | 4.41 | -6,902 | 0 |
| put sell 2.0% below, E1, all | dev | 54 | 98.1% | 17,403 | 14,023 | 3.46 | -7,081 | 0 |
| put sell 1.0% below, 300 pts protection, E1, expiry<=2 | dev | 32 | 96.9% | 18,010 | 13,949 | 17.01 | -1,125 | 0 |

**Chosen on development:** put sell 1.0% below, E1, expiry<=2.

2025-26 (once):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 26 | 88.5% | -6,151 | -7,838 | 0.74 | -19,723 | 0 |

Entry variants on 2025-26 (net at 1 point): skip/all -6,151, skip/one -7,510, next/all -6,151, next/one -7,510

**Clear and robust on 2025-26: NO - do not attach.**

# Round 5: sideways, stricter choice (45+ trades, profitable in 2023 and 2024 separately)

Settings passing: **11**.

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| strangle put 2.0% / call 2.0%, E1, all (2023 2,678 / 2024 19,361 at 2 pts) | dev | 49 | 95.9% | 28,521 | 22,040 | 4.59 | -6,710 | 0 |
| put sell 1.0% below, N1, all (2023 2,289 / 2024 18,816 at 2 pts) | dev | 55 | 87.3% | 27,600 | 21,104 | 4.58 | -3,912 | 0 |
| strangle put 2.0% / call 2.5%, E1, all (2023 1,288 / 2024 14,132 at 2 pts) | dev | 45 | 97.8% | 23,566 | 15,420 | 4.41 | -6,902 | 0 |
| put sell 2.0% below, E1, all (2023 2,100 / 2024 11,922 at 2 pts) | dev | 54 | 98.1% | 17,403 | 14,023 | 3.46 | -7,081 | 0 |
| put sell 1.0% below, E1, vix<=15 (2023 10,296 / 2024 3,073 at 2 pts) | dev | 46 | 93.5% | 16,355 | 13,369 | 1.50 | -18,945 | 0 |
| put sell 1.0% below, N1, vix<=15 (2023 2,289 / 2024 10,943 at 2 pts) | dev | 46 | 87.0% | 18,623 | 13,231 | 3.60 | -3,912 | 0 |
| strangle put 1.5% / call 2.0%, E1, all (2023 4,777 / 2024 7,705 at 2 pts) | dev | 50 | 90.0% | 20,547 | 12,482 | 1.80 | -12,805 | 0 |
| strangle put 2.0% / call 1.5%, E1, all (2023 410 / 2024 11,211 at 2 pts) | dev | 54 | 85.2% | 18,549 | 11,621 | 1.61 | -9,878 | 0 |

**Chosen on development:** strangle put 2.0% / call 2.0%, E1, all.

2025-26 (second look for sideways days):

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2025-26 | 50 | 94.0% | 4,728 | -1,360 | 1.11 | -24,211 | 0 |

Entry variants on 2025-26 (net at 1 point): skip/all 4,728, skip/one 1,523, next/all 6,891, next/one -28,821

**Clear and robust on 2025-26: NO - stand aside.**

## Verdict, sideways days (rounds 4-5, 1 Dec 2026)

- Round 4 (252 settings: put sell, call sell, uneven strangle; naked / protected; hold to expiry / close next day;
  3 filters): 54 clear and robust on development; the choice (put sell 1% below, expiry within 2 days: only 33
  trades) **lost Rs -6,151 on 2025-26**.
- Round 5 (stricter: 45+ trades, profitable in 2023 and 2024 separately): 11 passed; the choice (strangle 2% / 2%)
  made Rs +4,728 at 1 point but **lost Rs -1,360 at 2 points**, profit factor 1.11, and one entry variant lost
  Rs -28,821. **Not clear.**
- Why: about 65 sideways calls per period, and a sideways day says little about the next days until expiry; the
  trades are the same "sell far options" trades as every other day, without an edge from the call.
- **Sideways days: stand aside.** The loop stopped by the plan's rule (round 5 was declared the last).
