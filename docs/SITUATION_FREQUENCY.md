# How often the attached situations trade (REAL prices, 2022 - Nov 2026)

Made by `tools/situation_frequency.py`. A trade is counted when the situation fits, it is not an expiry
day, a real closing price exists for every leg, the credit is positive and (spreads) the largest possible
loss is within Rs 31,500. Same trade on the same day = ONE trade. Bullish = close move +0.39% or more.

## Each situation

| Situation | Trade | Days it fits | Trades taken | Per month | Won | Net Rs |
|---|---|---|---|---|---|---|
| bullish: put 2% | put 2% (naked) | 388 | 314 | 5.4 | 97% | 222,419 |
| bullish: put 1% | put 1% (naked) | 388 | 315 | 5.4 | 92% | 360,879 |
| quiet up | A | 174 | 43 | 0.7 | 95% | 20,652 |
| narrow range | A | 262 | 37 | 0.6 | 97% | 28,614 |
| rise streak | A | 214 | 54 | 0.9 | 96% | 69,120 |
| midcap leads | A | 239 | 82 | 1.4 | 93% | 110,488 |
| bank leads | A | 179 | 88 | 1.5 | 95% | 125,736 |
| many at the high | A | 195 | 58 | 1.0 | 97% | 78,210 |
| VIX 5-day fall | A | 145 | 48 | 0.8 | 98% | 68,493 |
| monthly-expiry week | A | 279 | 104 | 1.8 | 97% | 212,807 |
| 3 days before expiry | B | 258 | 164 | 2.8 | 98% | 26,075 |
| Monday | B | 243 | 115 | 2.0 | 99% | 32,270 |
| uptrend | B | 626 | 195 | 3.3 | 98% | 45,814 |
| VIX 12-16 | B | 554 | 195 | 3.3 | 99% | 38,497 |
| IT up 1%+ | B | 232 | 96 | 1.6 | 98% | 38,615 |
| bearish: first fall | B | 80 | 35 | 0.6 | 100% | 21,778 |
| bearish: many at the low | C | 120 | 83 | 1.4 | 92% | 48,841 |
| expiry day, uptrend | E | 134 | 75 | 1.3 | 99% | 30,840 |
| leftover mild down | D | 107 | 72 | 1.2 | 96% | 37,493 |
| leftover narrow range | F | 210 | 56 | 1.0 | 98% | 12,549 |
| leftover calm | G | 189 | 86 | 1.5 | 100% | 25,436 |
| leftover low VIX | H | 101 | 21 | 0.4 | 100% | 6,141 |
| leftover expiry day after an up day | I | 91 | 75 | 1.3 | 97% | 34,079 |
| leftover expiry day after a down day | E | 90 | 56 | 1.0 | 95% | 30,101 |

## The whole tool (each trade once a day)

- Trading days: 1210 (256 weeks).
- Days with at least one trade: **1110 (92%)**.
- Trades in all: **1868**, about **7.3 a week**; won 96.0%; net Rs 1,311,144.
- Weeks with no trade: **1 of 256 (0%)**.
- Trades per week: median 7, most 17.

| Trade | Days taken | Won | Net Rs |
|---|---|---|---|
| put 2% (naked) | 314 | 97% | 222,419 |
| put 1% (naked) | 315 | 92% | 360,879 |
| A: put spread 3% / 500, expiry after next | 316 | 95% | 396,657 |
| B: put spread 3% / 400, nearest expiry | 399 | 98% | 105,708 |
| C: call spread 3% / 400, expiry after next | 83 | 92% | 48,841 |
| D: call spread 1% / 400, nearest expiry | 72 | 96% | 37,493 |
| E: call spread 3% / 400, entered ON an expiry day, next expiry | 131 | 97% | 60,941 |
| F: iron condor put 1.5% / call 2.5%, 300 wings, nearest expiry | 56 | 98% | 12,549 |
| G: put spread 4.5% / 400, third expiry | 86 | 100% | 25,436 |
| H: put spread 4% / 400, third expiry | 21 | 100% | 6,141 |
| I: put spread 4.5% / 400, entered ON an expiry day, expiry after next | 75 | 97% | 34,079 |

## Coverage by day type (share of days with at least one trade)

| Day type | Days | With a trade |
|---|---|---|
| bullish | 388 | 97% |
| bearish | 324 | 87% |
| sideways | 146 | 90% |
| other | 352 | 91% |
