# Climate test: result

Made by `tools/climate_test.py`; plan `docs/CLIMATE_TEST_PLAN.md`.

## The day-type stand-in against the real in-day calls (Apr 2023 - Nov 2026)

| In-day call | Days | Close-move type the same |
|---|---|---|
| bullish | 298 | 89% |
| bearish | 247 | 84% |
| sideways | 132 | 66% |

## put 2% below (every bullish close day, no expiry-day entry)

| Year | Trades (est.) | Won (est.) | Net est. | Net est. premiums -20% | Worst est. | Net REAL | Trades REAL |
|---|---|---|---|---|---|---|---|
| 2017 | 62 | 97% | 99,081 | 44,646 | -10,506 | - | - |
| 2018 | 80 | 84% | 24,125 | -72,746 | -34,813 | - | - |
| 2019 | 59 | 98% | 73,033 | 33,568 | -8,481 | - | - |
| 2020 | 85 | 98% | 105,367 | 18,316 | -84,149 | - | - |
| 2021 | 68 | 96% | 73,670 | 23,239 | -9,972 | - | - |
| 2022 | 70 | 99% | 110,456 | 49,285 | -3,960 | 103,220 | 71 |
| 2023 | 56 | 98% | 26,784 | 6,748 | -257 | 27,235 | 69 |
| 2024 | 53 | 96% | 33,592 | -5,284 | -17,777 | 40,966 | 54 |
| 2025 | 54 | 100% | 54,317 | 21,314 | 3 | 58,501 | 65 |
| 2026 | 49 | 92% | -28,828 | -67,636 | -26,835 | -7,503 | 55 |

COVID crash (Feb-Apr 2020), estimated: 14 trades, net -27,163, worst -84,149.
Profitable years (real from 2022, else estimated at premiums -20%): **8 of 10**; worst year -72,746; best real year 103,220. **Keeps clear status: YES.**

## put 1% below (every bullish close day, no expiry-day entry)

| Year | Trades (est.) | Won (est.) | Net est. | Net est. premiums -20% | Worst est. | Net REAL | Trades REAL |
|---|---|---|---|---|---|---|---|
| 2017 | 67 | 88% | 91,482 | 31,451 | -16,200 | - | - |
| 2018 | 81 | 80% | -37,596 | -139,402 | -40,922 | - | - |
| 2019 | 66 | 94% | 86,381 | 36,117 | -14,289 | - | - |
| 2020 | 88 | 88% | 116,568 | 20,180 | -90,429 | - | - |
| 2021 | 70 | 90% | 94,611 | 25,723 | -18,534 | - | - |
| 2022 | 71 | 90% | 142,382 | 61,212 | -12,650 | 155,582 | 71 |
| 2023 | 69 | 94% | 45,268 | 4,352 | -12,546 | 41,216 | 69 |
| 2024 | 55 | 87% | 28,380 | -33,365 | -32,300 | 53,186 | 55 |
| 2025 | 65 | 95% | 98,121 | 39,368 | -11,893 | 108,587 | 65 |
| 2026 | 56 | 86% | -47,574 | -108,601 | -40,789 | 2,308 | 55 |

COVID crash (Feb-Apr 2020), estimated: 17 trades, net -32,919, worst -90,429.
Profitable years (real from 2022, else estimated at premiums -20%): **9 of 10**; worst year -139,402; best real year 155,582. **Keeps clear status: YES.**

## put spread 1% / 800 (every bullish close day, no expiry-day entry)

| Year | Trades (est.) | Won (est.) | Net est. | Net est. premiums -20% | Worst est. | Net REAL | Trades REAL |
|---|---|---|---|---|---|---|---|
| 2017 | 63 | 87% | 83,318 | 26,061 | -16,280 | - | - |
| 2018 | 81 | 79% | -64,195 | -151,103 | -41,857 | - | - |
| 2019 | 65 | 94% | 74,554 | 29,658 | -14,369 | - | - |
| 2020 | 88 | 88% | 140,116 | 56,700 | -43,361 | - | - |
| 2021 | 70 | 90% | 84,090 | 19,549 | -18,638 | - | - |
| 2022 | 71 | 90% | 125,204 | 53,098 | -12,825 | 129,646 | 71 |
| 2023 | 65 | 94% | 39,134 | -262 | -12,626 | 26,687 | 69 |
| 2024 | 55 | 87% | 12,115 | -40,356 | -32,682 | 28,893 | 55 |
| 2025 | 63 | 95% | 81,548 | 31,864 | -11,976 | 82,205 | 65 |
| 2026 | 56 | 86% | -69,719 | -117,985 | -42,021 | -30,595 | 55 |

COVID crash (Feb-Apr 2020), estimated: 17 trades, net 930, worst -43,361.
Profitable years (real from 2022, else estimated at premiums -20%): **8 of 10**; worst year -151,103; best real year 129,646. **Keeps clear status: NO.**

## Estimate against real prices, 2022-26 (same trades)

| Situation | Trades | Net estimated | Net real |
|---|---|---|---|
| put 1% below | 315 | 261,948 | 360,879 |
| put 2% below | 281 | 193,662 | 216,759 |
| put spread 1% / 800 | 309 | 184,466 | 236,428 |

## Step 2: bearish days (324 development days 2017-2021, 324 final days 2022-26)

Settings: 46. Profitable in 4+ of 5 development years at premiums -20% (and 30+ trades, worst within Rs -31,500): **1**.

| Setting | Dev trades | Dev won | Dev net (est.) | Dev net (premiums -20%) | Years 2017-21 at -20% | Dev worst |
|---|---|---|---|---|---|---|
| put buy put 1.0%, 200 pts | 247 | 22% | 126,326 | 169,913 | -23k / +152k / +5k / +31k / +4k | -2,639 |

**Chosen on development:** put buy put 1.0%, 200 pts.

Final 2022 - Nov 2026, REAL prices:

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| chosen | 2022-26 | 242 | 16.1% | 135 | -22,838 | 1.00 | -5,009 | 0 |

By year (real, 1 point): 2022 18,969, 2023 23,645, 2024 12,634, 2025 -23,176, 2026 -31,938

Entry variants (real, 1 point): skip/all 135, skip/one 27,276, next/all -41,297, next/one 22,757

**Clear across climates: NO - stand aside.**

## Step 2: sideways days (158 development days 2017-2021, 146 final days 2022-26)

Settings: 42. Profitable in 4+ of 5 development years at premiums -20% (and 30+ trades): **0**.

| Setting | Dev trades | Dev won | Dev net (est.) | Dev net (premiums -20%) | Years 2017-21 at -20% | Dev worst |
|---|---|---|---|---|---|---|
| strangle put 2.0% call 3.0% | 119 | 85% | 212,128 | -7,587 | +33k / -8k / +4k / -46k / +10k | -38,269 |
| put sell put 2.0% | 133 | 91% | 90,792 | -28,234 | +27k / -6k / -3k / -54k / +9k | -38,728 |
| strangle put 2.0% call 3.0%, 500 pts | 119 | 82% | 138,196 | -35,493 | +23k / -22k / +1k / -43k / +6k | -31,310 |
| put sell put 2.0%, 800 pts | 127 | 91% | 71,263 | -39,394 | +23k / -9k / -4k / -56k / +7k | -38,808 |

**Nothing passes development. Sideways days: stand aside.**

# Step 3: climate-aware situations (NIFTY above / below its 200-day average)

## bullish days in up-climate (300 development days, 257 final days)

Settings: 12. Passing development: **0**. Stand aside.

## bullish days in down-climate (143 development days, 131 final days)

Settings: 12. Passing development: **7**. Chosen: **put sell put 2.0%, 800 pts** (development 111 trades, 94% won, Rs 193,652; years at -20%: 2017 +29k, 2018 +17k, 2019 +7k, 2020 +25k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 96 | 94.8% | 35,221 | 23,471 | 1.39 | -25,828 | 0 |

By year (real): 2022 48,139, 2023 2,692, 2024 3,634, 2025 20,888, 2026 -40,133
Entry variants (real): skip/all 35,221, skip/one 4,046, next/all 25,103, next/one -37,183

**Clear: NO.**

## bearish days in up-climate (227 development days, 214 final days)

Settings: 46. Passing development: **0**. Stand aside.

## bearish days in down-climate (97 development days, 110 final days)

Settings: 46. Passing development: **0**. Stand aside.

## sideways days in up-climate (104 development days, 112 final days)

Settings: 42. Passing development: **0**. Stand aside.

## sideways days in down-climate (54 development days, 34 final days)

Settings: 42. Passing development: **0**. Stand aside.


## Verdict across climates (1 Dec 2026)

- **Bullish:** the naked puts 2% and 1% below keep their status (profitable in 8 and 9 of 10 years, real prices from
  2022), but the 10 years show their true risk: estimated worst single trades of Rs -84,149 / -90,429 in the COVID
  crash, losing years in 2018 (estimated) and 2026 so far. The bull put spread 1% / 800 was **detached** (its 2018
  loss, Rs -151,103 estimated, exceeds its best real year).
- **Bearish (step 2):** only buying a put spread passed 2017-2021 (thanks to 2018); with real prices it won 2022-24
  and lost 2025-26: break-even, not clear. **Sideways (step 2):** nothing passed 2017-2021.
- **Climate-aware (step 3, NIFTY vs its 200-day average):** no bearish or sideways family passed development in either
  climate; the best bullish down-climate put spread lost in 2026 and in one entry variant: not clear.
- **What this means:** every rule found is "sell far options, earn small premiums, take rare large losses"; it pays in
  most years and loses in some climates. No tested rule earns on bearish or sideways days across climates, so the tool
  stands aside on those days. Standing aside is the tested best action there, not a missing feature.
- Loop stopped (step 3 was declared the last). Stronger proof needs real option prices for 2017-2021.

**Correction (1 Dec 2026):** the step 3 run above had a bug - days before NIFTY had 200 days of history (Jan-Sep
2017) were counted as down-climate instead of unknown. Fixed (test added) and step 3 re-run below; the run above is
superseded.

# Step 3: climate-aware situations (NIFTY above / below its 200-day average)

## bullish days in up-climate (300 development days, 257 final days)

Settings: 12. Passing development: **0**. Stand aside.

## bullish days in down-climate (94 development days, 131 final days)

Settings: 12. Passing development: **7**. Chosen: **put sell put 2.0%, 800 pts** (development 72 trades, 92% won, Rs 131,905; years at -20%: 2018 +17k, 2019 +7k, 2020 +25k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 96 | 94.8% | 35,221 | 23,471 | 1.39 | -25,828 | 0 |

By year (real): 2022 48,139, 2023 2,692, 2024 3,634, 2025 20,888, 2026 -40,133
Entry variants (real): skip/all 35,221, skip/one 4,046, next/all 25,103, next/one -37,183

**Clear: NO.**

## bearish days in up-climate (227 development days, 214 final days)

Settings: 46. Passing development: **0**. Stand aside.

## bearish days in down-climate (69 development days, 110 final days)

Settings: 46. Passing development: **3**. Chosen: **put buy put 1.0%, 200 pts** (development 52 trades, 25% won, Rs 42,012; years at -20%: 2018 +11k, 2019 +4k, 2020 +25k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 87 | 14.9% | -37,438 | -48,316 | 0.74 | -3,942 | 0 |

By year (real): 2022 11,908, 2023 -8,035, 2024 -1,735, 2025 -14,943, 2026 -24,632
Entry variants (real): skip/all -37,438, skip/one -22,912, next/all -51,251, next/one -9,414

**Clear: NO.**

## sideways days in up-climate (104 development days, 112 final days)

Settings: 42. Passing development: **0**. Stand aside.

## sideways days in down-climate (13 development days, 34 final days)

Settings: 42. Passing development: **0**. Stand aside.


**After the correction:** the same verdict. Bearish days in down-climate now passed development (buy put spread
1% / 200) but lost Rs -37,438 with real prices in 2022-26 (4 of 5 years negative). No climate-aware rule is clear.

# Round 6: more situations (not just the day type), 2 expiries

## big fall (121 development days, 120 final days)

Settings: 68. Passing development: **4**. Chosen: **call buy call 1.0% above, 200 pt spread, expiry after next** (development 102 trades, 56% won, Rs 404,470, worst -3,884; years at -20%: 2017 +38k, 2018 +96k, 2019 +21k, 2020 +167k, 2021 +66k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 93 | 26.9% | -89,723 | -101,807 | 0.67 | -6,112 | 0 |

By year (real): 2022 -23,472, 2023 -19,413, 2024 18,125, 2025 -5,312, 2026 -59,652
Entry variants (real): skip/all -89,723, skip/one -87,492, next/all -37,951, next/one -36,979
Real prices found: 100%.

**Clear: NO.**

## fall streak (89 development days, 95 final days)

Settings: 68. Passing development: **7**. Chosen: **call buy call 1.0% above, 200 pt spread, expiry after next** (development 74 trades, 49% won, Rs 250,741, worst -4,110; years at -20%: 2017 +82k, 2018 +67k, 2019 +20k, 2020 +39k, 2021 +37k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 77 | 32.5% | -37,090 | -47,095 | 0.82 | -6,112 | 0 |

By year (real): 2022 36,704, 2023 -22,916, 2024 -8,208, 2025 -32,587, 2026 -10,083
Entry variants (real): skip/all -37,090, skip/one -26,925, next/all -37,694, next/one -48,210
Real prices found: 100%.

**Clear: NO.**

## bearish in fear (84 development days, 70 final days)

Settings: 68. Passing development: **7**. Chosen: **call buy call 1.0% above, 200 pt spread, expiry after next** (development 72 trades, 62% won, Rs 384,321, worst -4,106; years at -20%: 2018 +205k, 2019 +12k, 2020 +106k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 50 | 38.0% | -4,923 | -11,419 | 0.97 | -6,112 | 0 |

By year (real): 2022 31,258, 2023 0, 2024 23,191, 2025 -799, 2026 -58,573
Entry variants (real): skip/all -4,923, skip/one 14,380, next/all 66,193, next/one 22,019
Real prices found: 100%.

**Clear: NO.**

## bearish in calm (125 development days, 146 final days)

Settings: 68. Passing development: **7**. Chosen: **call buy call 0.0% above, expiry after next** (development 102 trades, 40% won, Rs 203,146, worst -15,544; years at -20%: 2018 +87k, 2019 +43k, 2020 +15k, 2021 +241k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 109 | 26.6% | -266,607 | -273,695 | 0.70 | -18,516 | 0 |

By year (real): 2022 20,893, 2023 -30,655, 2024 -89,305, 2025 8,226, 2026 -175,766
Entry variants (real): skip/all -266,607, skip/one -64,331, next/all -427,917, next/one -129,583
Real prices found: 100%.

**Clear: NO.**

## quiet up (168 development days, 174 final days)

Settings: 68. Passing development: **20**. Chosen: **put sell put 3.0% below, expiry after next** (development 148 trades, 97% won, Rs 765,482, worst -13,036; years at -20%: 2017 +124k, 2018 +129k, 2019 +54k, 2020 +73k, 2021 +56k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 140 | 95.7% | 119,230 | 110,143 | 2.30 | -39,729 | 0 |

By year (real): 2022 17,577, 2023 10,546, 2024 41,751, 2025 30,922, 2026 18,434
Entry variants (real): skip/all 119,230, skip/one 114,244, next/all 117,466, next/one 117,838
Real prices found: 99%.

**Clear: NO.**

## quiet down (143 development days, 178 final days)

Settings: 68. Passing development: **5**. Chosen: **call buy call 1.0% above, 200 pt spread, expiry after next** (development 122 trades, 48% won, Rs 375,454, worst -4,243; years at -20%: 2017 +216k, 2018 +60k, 2019 +7k, 2020 +60k, 2021 +27k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 134 | 30.6% | 13,183 | -4,229 | 1.04 | -5,762 | 0 |

By year (real): 2022 -52,822, 2023 22,884, 2024 6,564, 2025 1,484, 2026 35,074
Entry variants (real): skip/all 13,183, skip/one -13,716, next/all -12,523, next/one -18,714
Real prices found: 100%.

**Clear: NO.**

## big rise (146 development days, 120 final days)

Settings: 68. Passing development: **9**. Chosen: **call buy call 1.0% above, 200 pt spread, expiry after next** (development 117 trades, 53% won, Rs 383,099, worst -4,340; years at -20%: 2017 +62k, 2018 +67k, 2019 +21k, 2020 +177k, 2021 +51k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 98 | 33.7% | 14,814 | 2,080 | 1.06 | -5,707 | 0 |

By year (real): 2022 -18,807, 2023 20,023, 2024 2,346, 2025 -1,874, 2026 13,126
Entry variants (real): skip/all 14,814, skip/one -37,611, next/all 11,466, next/one -31,081
Real prices found: 100%.

**Clear: NO.**

## sideways in calm (57 development days, 82 final days)

Settings: 68. Passing development: **5**. Chosen: **call buy call 0.0% above, expiry after next** (development 49 trades, 41% won, Rs 103,117, worst -15,761; years at -20%: 2018 +81k, 2019 +4k, 2020 +36k, 2021 +39k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 64 | 28.1% | -162,571 | -166,732 | 0.67 | -17,466 | 0 |

By year (real): 2022 -25,021, 2023 8,037, 2024 -15,259, 2025 -44,628, 2026 -85,700
Entry variants (real): skip/all -162,571, skip/one -21,229, next/all -161,887, next/one -60,058
Real prices found: 100%.

**Clear: NO.**

## sideways in fear (49 development days, 64 final days)

Settings: 68. Passing development: **5**. Chosen: **put sell put 3.0% below, 500 pt spread, expiry after next** (development 41 trades, 93% won, Rs 138,279, worst -26,501; years at -20%: 2018 +20k, 2019 +25k, 2020 +1k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 50 | 94.0% | 14,891 | 8,476 | 1.25 | -29,734 | 0 |

By year (real): 2022 -8,908, 2023 47, 2024 25,662, 2025 9,128, 2026 -11,039
Entry variants (real): skip/all 14,891, skip/one -8,980, next/all 27,309, next/one -14,112
Real prices found: 100%.

**Clear: NO.**


# Round 7: conservative development prices, loss capped by design

## big fall (121 development days, 120 final days)

Settings: 120. Passing development: **0**. Not clear.

## fall streak (89 development days, 95 final days)

Settings: 120. Passing development: **5**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 39 trades, 95% won, Rs 51,316, worst -27,206; years at -20%: 2017 +14k, 2018 +7k, 2020 +10k, 2021 +11k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 12 | 83.3% | -19,392 | 3,232 | 0.55 | -25,015 | 0 |

By year (real): 2022 -29,722, 2023 1,436, 2024 0, 2025 3,700, 2026 5,193
Entry variants (real): skip/all -19,392, skip/one -4,381, next/all -1,997, next/one 10,657
Real prices found: 100%.

**Clear: NO.**

## bearish in fear (84 development days, 70 final days)

Settings: 120. Passing development: **0**. Not clear.

## bearish in calm (125 development days, 146 final days)

Settings: 120. Passing development: **0**. Not clear.

## quiet up (168 development days, 174 final days)

Settings: 120. Passing development: **20**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 140 trades, 97% won, Rs 346,146, worst -15,816; years at -20%: 2017 +121k, 2018 +77k, 2019 +52k, 2020 +48k, 2021 +47k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 43 | 95.3% | 20,652 | 9,521 | 1.35 | -31,342 | 0 |

By year (real): 2022 2,608, 2023 3,565, 2024 13,229, 2025 8,363, 2026 -7,113
Entry variants (real): skip/all 20,652, skip/one 31,412, next/all 6,713, next/one 67,423
Real prices found: 98%.

**Clear: YES - attach.**

## quiet down (143 development days, 178 final days)

Settings: 120. Passing development: **5**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 51 trades, 94% won, Rs 79,148, worst -14,462; years at -20%: 2017 +30k, 2018 +17k, 2019 +11k, 2020 +14k, 2021 +7k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 4 | 75.0% | -25,207 | -25,726 | 0.16 | -30,177 | 0 |

By year (real): 2022 -25,207, 2023 0, 2024 0, 2025 0, 2026 0
Entry variants (real): skip/all -25,207, skip/one -25,207, next/all -11,836, next/one -14,556
Real prices found: 100%.

**Clear: NO.**

## big rise (146 development days, 120 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 62 trades, 97% won, Rs 93,122, worst -28,140; years at -20%: 2017 +15k, 2018 +18k, 2020 +28k, 2021 +21k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 17 | 94.1% | 18,129 | 15,001 | 2.25 | -14,514 | 0 |

By year (real): 2022 14,294, 2023 0, 2024 6,061, 2025 3,624, 2026 -5,849
Entry variants (real): skip/all 18,129, skip/one 17,080, next/all 32,029, next/one 39,224
Real prices found: 100%.

**Clear: NO.**

## sideways in calm (57 development days, 82 final days)

Settings: 120. Passing development: **0**. Not clear.

## sideways in fear (49 development days, 64 final days)

Settings: 120. Passing development: **0**. Not clear.


## Rounds 6-7 verdict (1 Dec 2026)

- **Attached (status "tested"):** `nifty_quiet_up_put_spread_3pct_500`: on a QUIET UP day (NIFTY +0.11% to +0.39%
  at 15:05, any in-day call), sell the put 3% below and buy the put 500 points lower, on the weekly expiry after the
  nearest one; no entry if the largest possible loss is over Rs 31,500. Real prices 2022 - Nov 2026: 43 trades, 95.3%
  won, Rs +20,652 (2 points: +9,521), profit factor 1.35, worst Rs -31,342; all four entry variants profitable;
  2026 so far Rs -7,113. A **thin** edge: it passed the rule, but only just.
- **Not clear (stand aside):** big fall, fall streak, bearish in fear, bearish in calm, quiet down, big rise, sideways
  in calm, sideways in fear. Big rise came closest (real: 17 trades, PF 2.25, all variants profitable) but has fewer
  than 30 trades.
- **Lesson kept:** estimated prices make bought options look cheap (round 6 picked bought calls 7 times; all lost
  with real prices). Development with estimates must price bought options higher (x 1.3) and sold ones lower (x 0.8).
- **The loop stops here.** The real-price years 2022-26 have now been used by rounds 1-7. Another round on the same
  years would find something that fits them by chance. New evidence comes from the live paper record (every 15:05
  run) and, if obtained, real 2017-21 option prices.

# Round 8: day-shape situations (gaps, range, streaks, 20-day high / low, VIX change)

## gap up fades (226 development days, 165 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 104 trades, 95% won, Rs 149,637, worst -20,860; years at -20%: 2017 +32k, 2018 +52k, 2020 +35k, 2021 +21k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 8 | 100.0% | 16,032 | 13,175 | inf | 1,037 | 0 |

By year (real): 2022 8,792, 2023 0, 2024 3,200, 2025 0, 2026 4,040
Entry variants (real): skip/all 16,032, skip/one 14,631, next/all -13,986, next/one -19,862
Real prices found: 89%.

**Clear: NO.**

## gap up holds (218 development days, 160 final days)

Settings: 120. Passing development: **10**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 161 trades, 96% won, Rs 130,790, worst -9,951; years at -20%: 2017 +27k, 2018 +19k, 2019 +11k, 2020 +42k, 2021 +32k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 80 | 97.5% | 8,620 | -299 | 1.30 | -14,957 | 0 |

By year (real): 2022 17,809, 2023 1,471, 2024 4,909, 2025 3,932, 2026 -19,501
Entry variants (real): skip/all 8,620, skip/one 6,422, next/all 22,804, next/one 8,155
Real prices found: 100%.

**Clear: NO.**

## gap down recovers (64 development days, 112 final days)

Settings: 120. Passing development: **1**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 43 trades, 88% won, Rs 26,317, worst -6,378; years at -20%: 2018 +19k, 2020 +1k, 2021 +1k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 35 | 85.7% | -45,677 | -43,826 | 0.27 | -25,694 | 0 |

By year (real): 2022 -5,819, 2023 800, 2024 1,085, 2025 -17,052, 2026 -24,691
Entry variants (real): skip/all -45,677, skip/one -46,555, next/all -28,424, next/one -41,841
Real prices found: 100%.

**Clear: NO.**

## gap down extends (70 development days, 99 final days)

Settings: 120. Passing development: **0**. Not clear.

## narrow range (190 development days, 262 final days)

Settings: 120. Passing development: **18**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 164 trades, 95% won, Rs 363,585, worst -21,697; years at -20%: 2017 +266k, 2018 +20k, 2019 +28k, 2020 +20k, 2021 +29k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 37 | 97.3% | 28,614 | 20,089 | 1.91 | -31,342 | 0 |

By year (real): 2022 -22,812, 2023 1,280, 2024 28,362, 2025 12,623, 2026 9,161
Entry variants (real): skip/all 28,614, skip/one 12,491, next/all 30,428, next/one 29,100
Real prices found: 97%.

**Clear: YES - attach.**

## wide range (240 development days, 158 final days)

Settings: 120. Passing development: **0**. Not clear.

## rise streak (241 development days, 214 final days)

Settings: 120. Passing development: **26**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 200 trades, 96% won, Rs 449,784, worst -20,153; years at -20%: 2017 +122k, 2018 +28k, 2019 +84k, 2020 +146k, 2021 +71k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 54 | 96.3% | 69,120 | 61,139 | 3.23 | -29,187 | 0 |

By year (real): 2022 53,813, 2023 0, 2024 13,282, 2025 10,927, 2026 -8,902
Entry variants (real): skip/all 69,120, skip/one 28,298, next/all 41,654, next/one 49,072
Real prices found: 100%.

**Clear: YES - attach.**

## near 20-day high (397 development days, 310 final days)

Settings: 120. Passing development: **19**. Chosen: **put spread put 4.0% below, 500 pt spread, expiry after next** (development 291 trades, 96% won, Rs 491,742, worst -29,824; years at -20%: 2017 +214k, 2018 +27k, 2019 +60k, 2020 +141k, 2021 +51k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 28 | 100.0% | 43,531 | 36,166 | inf | 1,011 | 0 |

By year (real): 2022 19,366, 2023 0, 2024 4,647, 2025 12,122, 2026 7,397
Entry variants (real): skip/all 43,531, skip/one 25,070, next/all 40,170, next/one 32,320
Real prices found: 97%.

**Clear: NO.**

## near 20-day low (111 development days, 176 final days)

Settings: 120. Passing development: **0**. Not clear.

## VIX falling (129 development days, 136 final days)

Settings: 120. Passing development: **1**. Chosen: **put spread put 4.0% below, 500 pt spread, next expiry** (development 30 trades, 93% won, Rs 35,306, worst -11,504; years at -20%: 2017 +7k, 2018 +0k, 2020 +22k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 6 | 100.0% | 9,930 | 7,287 | inf | 1,055 | 0 |

By year (real): 2022 3,810, 2023 0, 2024 1,972, 2025 1,068, 2026 3,080
Entry variants (real): skip/all 9,930, skip/one 9,930, next/all 22,665, next/one 15,233
Real prices found: 100%.

**Clear: NO.**

## VIX rising (96 development days, 86 final days)

Settings: 120. Passing development: **0**. Not clear.

## strong close (401 development days, 399 final days)

Settings: 120. Passing development: **6**. Chosen: **put spread put 4.0% below, 500 pt spread, expiry after next** (development 277 trades, 94% won, Rs 291,409, worst -30,044; years at -20%: 2017 +151k, 2018 +3k, 2019 +55k, 2020 +22k, 2021 +60k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 72 | 94.4% | 40,959 | 20,428 | 1.46 | -30,720 | 0 |

By year (real): 2022 -14,463, 2023 1,455, 2024 11,366, 2025 15,431, 2026 27,171
Entry variants (real): skip/all 40,959, skip/one 68,227, next/all -50,329, next/one 3,605
Real prices found: 96%.

**Clear: NO.**

## weak close (315 development days, 321 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 130 trades, 91% won, Rs 141,958, worst -27,938; years at -20%: 2017 +53k, 2018 +28k, 2019 +17k, 2020 +19k, 2021 +25k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 19 | 94.7% | 13,047 | 29,859 | 1.62 | -21,056 | 0 |

By year (real): 2022 -6,906, 2023 0, 2024 1,312, 2025 0, 2026 18,640
Entry variants (real): skip/all 13,047, skip/one 7,551, next/all 31,213, next/one 10,420
Real prices found: 100%.

**Clear: NO.**


## Round 8 verdict (1 Dec 2026)

- **Attached (status "tested"), both clear incl. profit in 2022-24 AND 2025-26:**
  - `nifty_narrow_range_put_spread_3pct_500`: day range under 0.6% -> put spread 3% / 500, expiry after next.
    Real: 37 trades, 97.3% won, Rs +28,614 (2 pts +20,089), PF 1.91, worst -31,342; 2022-24 +6,830, 2025-26 +21,784.
  - `nifty_rise_streak_put_spread_3pct_500`: up today after 2+ up closes -> the same trade.
    Real: 54 trades, 96.3% won, Rs +69,120 (2 pts +61,139), PF 3.23, worst -29,187; 2022-24 +67,095, 2025-26 +2,025.
- **Not clear:** gap up fades / holds, gap down recovers / extends, wide range, near 20-day high (28 trades, all won,
  but under 30), near 20-day low, VIX falling (6 trades) / rising, strong close (one entry variant lost), weak close.
- **Honest reading:** all three day situations (quiet up, narrow range, rise streak) use the SAME trade, a far put
  spread on a calm or rising day. They are three ways to recognise one edge, not three separate edges; on a day when
  several fit, the check says ONE TRADE. Five situations are attached in total; they cover bullish and calm / rising
  days. Bearish and wide-range / falling days still have nothing clear: stand aside.
- Every round adds chances of a lucky pass on 2022-26; the live paper record is the check on that.

# Round 9: breadth and sectors

## broad rally (372 development days, 352 final days)

Settings: 120. Passing development: **8**. Chosen: **put spread put 4.0% below, 500 pt spread, expiry after next** (development 267 trades, 94% won, Rs 339,347, worst -30,044; years at -20%: 2017 +186k, 2018 +12k, 2019 +35k, 2020 +41k, 2021 +65k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 63 | 93.7% | 36,291 | 19,726 | 1.46 | -28,210 | 0 |

By year (real): 2022 25,561, 2023 1,111, 2024 13,647, 2025 15,423, 2026 -19,450
Entry variants (real): skip/all 36,291, skip/one -18,019, next/all -26,690, next/one -13,709
Real prices found: 94%.

**Clear: NO.**

## broad fall (295 development days, 297 final days)

Settings: 120. Passing development: **0**. Not clear.

## split market (187 development days, 161 final days)

Settings: 120. Passing development: **0**. Not clear.

## midcap leads (233 development days, 239 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 191 trades, 94% won, Rs 375,503, worst -29,169; years at -20%: 2017 +130k, 2018 +39k, 2019 +41k, 2020 +59k, 2021 +107k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 82 | 92.7% | 110,488 | 112,206 | 2.74 | -27,010 | 0 |

By year (real): 2022 49,066, 2023 3,046, 2024 18,017, 2025 26,902, 2026 13,457
Entry variants (real): skip/all 110,488, skip/one 38,186, next/all 88,873, next/one 51,606
Real prices found: 95%.

Luck check (reported only): 5% of random same-size day sets earned as much.
Same trade as: quiet up / narrow range / rise streak (put spread 3% / 500, expiry after next).

**Clear: YES - attach.**

## midcap lags (231 development days, 224 final days)

Settings: 120. Passing development: **0**. Not clear.

## bank leads (228 development days, 179 final days)

Settings: 120. Passing development: **4**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 188 trades, 94% won, Rs 377,839, worst -30,031; years at -20%: 2017 +75k, 2018 +22k, 2019 +62k, 2020 +117k, 2021 +102k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 88 | 95.5% | 125,736 | 129,308 | 3.11 | -27,158 | 0 |

By year (real): 2022 32,128, 2023 5,684, 2024 26,330, 2025 19,387, 2026 42,209
Entry variants (real): skip/all 125,736, skip/one 61,554, next/all 133,456, next/one 47,634
Real prices found: 98%.

Luck check (reported only): 2% of random same-size day sets earned as much.
Same trade as: quiet up / narrow range / rise streak (put spread 3% / 500, expiry after next).

**Clear: YES - attach.**

## bank drags (248 development days, 163 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 112 trades, 93% won, Rs 114,116, worst -30,494; years at -20%: 2017 +34k, 2018 +31k, 2019 +11k, 2020 +5k, 2021 +34k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 22 | 100.0% | 45,015 | 41,213 | inf | 1,073 | 0 |

By year (real): 2022 21,954, 2023 1,436, 2024 7,097, 2025 1,914, 2026 12,613
Entry variants (real): skip/all 45,015, skip/one 36,151, next/all 18,853, next/one 31,491
Real prices found: 100%.

**Clear: NO.**

## defensive day (66 development days, 75 final days)

Settings: 120. Passing development: **9**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 52 trades, 98% won, Rs 125,729, worst -8,405; years at -20%: 2017 +41k, 2018 +3k, 2019 +15k, 2020 +40k, 2021 +27k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 28 | 89.3% | 27,501 | 23,863 | 1.85 | -29,863 | 0 |

By year (real): 2022 -6,334, 2023 2,862, 2024 13,241, 2025 1,850, 2026 15,882
Entry variants (real): skip/all 27,501, skip/one 15,276, next/all 34,040, next/one 12,107
Real prices found: 100%.

**Clear: NO.**

## IT leads (204 development days, 185 final days)

Settings: 120. Passing development: **0**. Not clear.


# Round 10: calendar

## 1 day before expiry (176 development days, 256 final days)

Settings: 120. Passing development: **0**. Not clear.

## 2 days before expiry (176 development days, 257 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 131 trades, 98% won, Rs 37,354, worst -24,495; years at -20%: 2018 +1k, 2019 +9k, 2020 +5k, 2021 +22k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 102 | 97.1% | 1,656 | -3,383 | 1.04 | -18,574 | 0 |

By year (real): 2022 -3,045, 2023 416, 2024 6,318, 2025 4,300, 2026 -6,333
Entry variants (real): skip/all 1,656, skip/one 1,656, next/all 1,656, next/one 1,656
Real prices found: 100%.

**Clear: NO.**

## 3 days before expiry (176 development days, 258 final days)

Settings: 120. Passing development: **5**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 160 trades, 97% won, Rs 79,008, worst -24,226; years at -20%: 2018 +4k, 2019 +22k, 2020 +12k, 2021 +41k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 164 | 97.6% | 26,075 | 21,005 | 1.54 | -25,016 | 0 |

By year (real): 2022 9,339, 2023 -3,794, 2024 5,894, 2025 8,875, 2026 5,761
Entry variants (real): skip/all 26,075, skip/one 26,075, next/all 29,417, next/one 26,301
Real prices found: 100%.

Luck check (reported only): 24% of random same-size day sets earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## 4+ days before expiry (700 development days, 438 final days)

Settings: 120. Passing development: **5**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 379 trades, 94% won, Rs 480,785, worst -29,129; years at -20%: 2017 +236k, 2018 +88k, 2019 +77k, 2020 +28k, 2021 +51k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 35 | 88.6% | -8,566 | 1,655 | 0.86 | -30,177 | 0 |

By year (real): 2022 -26,956, 2023 1,436, 2024 5,550, 2025 5,991, 2026 5,413
Entry variants (real): skip/all -8,566, skip/one -8,566, next/all 33,269, next/one 8,904
Real prices found: 97%.

**Clear: NO.**

## Monday (245 development days, 243 final days)

Settings: 120. Passing development: **4**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 229 trades, 96% won, Rs 143,490, worst -24,495; years at -20%: 2017 +51k, 2018 +5k, 2019 +28k, 2020 +17k, 2021 +43k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 115 | 99.1% | 32,270 | 19,972 | 2.29 | -25,016 | 0 |

By year (real): 2022 6,420, 2023 1,451, 2024 11,026, 2025 9,283, 2026 4,089
Entry variants (real): skip/all 32,270, skip/one 32,270, next/all 38,868, next/one 37,633
Real prices found: 100%.

Luck check (reported only): 18% of random same-size day sets earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## Friday (242 development days, 241 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 152 trades, 93% won, Rs 141,142, worst -30,494; years at -20%: 2017 +56k, 2018 +5k, 2019 +25k, 2020 +1k, 2021 +55k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 34 | 91.2% | 40 | 12,211 | 1.00 | -30,177 | 0 |

By year (real): 2022 -22,021, 2023 1,436, 2024 5,550, 2025 7,700, 2026 7,375
Entry variants (real): skip/all 40, skip/one 40, next/all 40, next/one 40
Real prices found: 97%.

**Clear: NO.**

## month start (180 development days, 177 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 4.0% below, 500 pt spread, next expiry** (development 76 trades, 93% won, Rs 78,812, worst -24,982; years at -20%: 2017 +36k, 2018 +4k, 2019 +19k, 2020 +18k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 6 | 100.0% | 12,397 | 10,625 | inf | 1,122 | 0 |

By year (real): 2022 2,590, 2023 0, 2024 5,813, 2025 0, 2026 3,995
Entry variants (real): skip/all 12,397, skip/one 7,709, next/all 16,467, next/one 9,189
Real prices found: 86%.

**Clear: NO.**

## month end (180 development days, 177 final days)

Settings: 120. Passing development: **0**. Not clear.

## before a holiday (68 development days, 70 final days)

Settings: 120. Passing development: **0**. Not clear.


# Round 11: trend and VIX level

## uptrend (above 50 and 200 day) (637 development days, 626 final days)

Settings: 120. Passing development: **5**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 428 trades, 96% won, Rs 219,995, worst -21,251; years at -20%: 2017 +13k, 2018 +12k, 2019 +70k, 2020 +46k, 2021 +79k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 195 | 98.5% | 45,814 | 40,143 | 3.98 | -6,473 | 0 |

By year (real): 2022 22,200, 2023 -4,562, 2024 13,801, 2025 12,514, 2026 1,861
Entry variants (real): skip/all 45,814, skip/one 25,398, next/all 44,441, next/one 28,155
Real prices found: 99%.

Luck check (reported only): 11% of random same-size day sets earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## pullback (above 200, below 50) (165 development days, 224 final days)

Settings: 120. Passing development: **0**. Not clear.

## downtrend (below 50 and 200) (146 development days, 267 final days)

Settings: 120. Passing development: **0**. Not clear.

## 5-day rise 2%+ (198 development days, 193 final days)

Settings: 120. Passing development: **10**. Chosen: **call spread call 3.0% above, 500 pt spread, expiry after next** (development 148 trades, 87% won, Rs 122,238, worst -24,413; years at -20%: 2018 +10k, 2019 +32k, 2020 +35k, 2021 +75k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 68 | 88.2% | 13,415 | -1,191 | 1.13 | -31,222 | 0 |

By year (real): 2022 22,192, 2023 1,712, 2024 10,505, 2025 11,860, 2026 -32,854
Entry variants (real): skip/all 13,415, skip/one -9,621, next/all 7,685, next/one 3,751
Real prices found: 94%.

**Clear: NO.**

## 5-day fall 2%+ (137 development days, 156 final days)

Settings: 120. Passing development: **0**. Not clear.

## VIX below 12 (16 development days, 283 final days)

Settings: 120. Passing development: **0**. Not clear.

## VIX 12-16 (419 development days, 554 final days)

Settings: 120. Passing development: **6**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 282 trades, 95% won, Rs 168,834, worst -18,996; years at -20%: 2017 +25k, 2018 +81k, 2019 +41k, 2020 +5k, 2021 +17k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 195 | 99.0% | 38,497 | 26,076 | 5.11 | -6,473 | 0 |

By year (real): 2022 1,039, 2023 4,198, 2024 11,363, 2025 11,002, 2026 10,893
Entry variants (real): skip/all 38,497, skip/one 20,017, next/all 47,181, next/one 21,159
Real prices found: 100%.

Luck check (reported only): 21% of random same-size day sets earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## VIX 16-20 (274 development days, 241 final days)

Settings: 120. Passing development: **6**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 221 trades, 95% won, Rs 363,261, worst -29,134; years at -20%: 2018 +16k, 2019 +160k, 2020 +44k, 2021 +139k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 168 | 90.5% | -17,285 | -31,562 | 0.95 | -31,342 | 0 |

By year (real): 2022 -156,515, 2023 9,991, 2024 20,016, 2025 63,868, 2026 45,356
Entry variants (real): skip/all -17,285, skip/one -58,203, next/all -21,458, next/one -56,766
Real prices found: 99%.

**Clear: NO.**

## VIX 20+ (300 development days, 132 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 238 trades, 91% won, Rs 354,534, worst -30,031; years at -20%: 2018 +24k, 2019 +56k, 2020 +139k, 2021 +135k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 91 | 86.8% | 64,002 | 51,210 | 1.30 | -30,243 | 0 |

By year (real): 2022 6,906, 2023 0, 2024 28,313, 2025 10,144, 2026 18,640
Entry variants (real): skip/all 64,002, skip/one -10,521, next/all 28,393, next/one -10,213
Real prices found: 91%.

**Clear: NO.**

## near 52-week high (371 development days, 344 final days)

Settings: 120. Passing development: **0**. Not clear.


# Round 12: the day after

## after a big fall (121 development days, 119 final days)

Settings: 120. Passing development: **0**. Not clear.

## after a big rise (147 development days, 120 final days)

Settings: 120. Passing development: **8**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 65 trades, 94% won, Rs 100,059, worst -27,938; years at -20%: 2017 +21k, 2018 +27k, 2019 +12k, 2020 +26k, 2021 +13k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 11 | 90.9% | 9,438 | 7,066 | 1.65 | -14,514 | 0 |

By year (real): 2022 13,364, 2023 0, 2024 4,237, 2025 0, 2026 -8,163
Entry variants (real): skip/all 9,438, skip/one 5,872, next/all 40,159, next/one 23,250
Real prices found: 100%.

**Clear: NO.**

## after 3+ down closes (128 development days, 157 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 85 trades, 98% won, Rs 72,651, worst -23,386; years at -20%: 2017 +16k, 2018 +5k, 2019 +15k, 2020 +17k, 2021 +20k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 61 | 95.1% | -29,025 | -16,173 | 0.54 | -25,016 | 0 |

By year (real): 2022 -40,813, 2023 1,000, 2024 4,422, 2025 2,738, 2026 3,628
Entry variants (real): skip/all -29,025, skip/one 1,353, next/all -49,200, next/one -35,421
Real prices found: 98%.

**Clear: NO.**

## after a narrow range day (190 development days, 262 final days)

Settings: 120. Passing development: **10**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 169 trades, 95% won, Rs 354,719, worst -29,255; years at -20%: 2017 +254k, 2018 +12k, 2019 +34k, 2020 +17k, 2021 +39k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 44 | 93.2% | -1,660 | -11,089 | 0.98 | -30,994 | 0 |

By year (real): 2022 -50,646, 2023 2,446, 2024 14,721, 2025 20,927, 2026 10,893
Entry variants (real): skip/all -1,660, skip/one 19,490, next/all -2,103, next/one 33,651
Real prices found: 98%.

**Clear: NO.**

## after a wide range day (240 development days, 158 final days)

Settings: 120. Passing development: **0**. Not clear.

## after a gap down (134 development days, 211 final days)

Settings: 120. Passing development: **0**. Not clear.

## after a gap up (444 development days, 325 final days)

Settings: 120. Passing development: **9**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 318 trades, 96% won, Rs 262,088, worst -24,226; years at -20%: 2017 +60k, 2018 +64k, 2019 +24k, 2020 +68k, 2021 +46k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 137 | 96.4% | 5,316 | -8,670 | 1.09 | -23,994 | 0 |

By year (real): 2022 8,271, 2023 856, 2024 12,814, 2025 1,344, 2026 -17,970
Entry variants (real): skip/all 5,316, skip/one -6,873, next/all 5,029, next/one 2,385
Real prices found: 100%.

**Clear: NO.**

## after a VIX fall (129 development days, 136 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 107 trades, 94% won, Rs 186,237, worst -29,156; years at -20%: 2017 +64k, 2018 +4k, 2019 +22k, 2020 +78k, 2021 +18k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 61 | 90.2% | 13,030 | 2,307 | 1.11 | -29,863 | 0 |

By year (real): 2022 -23,873, 2023 2,985, 2024 12,319, 2025 12,971, 2026 8,628
Entry variants (real): skip/all 13,030, skip/one 18,079, next/all 17,865, next/one 27,168
Real prices found: 97%.

**Clear: NO.**

## after a VIX rise (96 development days, 86 final days)

Settings: 120. Passing development: **1**. Chosen: **call spread call 3.0% above, 200 pt spread, next expiry** (development 53 trades, 94% won, Rs 18,130, worst -1,978; years at -20%: 2017 +4k, 2018 +8k, 2019 +2k, 2020 +3k, 2021 +2k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 23 | 95.7% | -3,566 | -6,315 | 0.72 | -12,612 | 0 |

By year (real): 2022 2,625, 2023 1,378, 2024 963, 2025 -12,422, 2026 3,890
Entry variants (real): skip/all -3,566, skip/one -4,928, next/all -600, next/one -6,258
Real prices found: 100%.

**Clear: NO.**

## after a weak close (315 development days, 320 final days)

Settings: 120. Passing development: **0**. Not clear.

## after a strong close (402 development days, 399 final days)

Settings: 120. Passing development: **4**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 278 trades, 96% won, Rs 189,166, worst -24,495; years at -20%: 2017 +77k, 2018 +28k, 2019 +36k, 2020 +15k, 2021 +34k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 157 | 96.2% | -29,656 | -19,196 | 0.63 | -21,138 | 0 |

By year (real): 2022 -19,603, 2023 2,649, 2024 -952, 2025 4,987, 2026 -16,736
Entry variants (real): skip/all -29,656, skip/one -25,015, next/all 7,044, next/one -17,080
Real prices found: 100%.

**Clear: NO.**


# Round 13: large-share breadth (48 shares)

## strong breadth (164 development days, 215 final days)

Settings: 120. Passing development: **8**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 140 trades, 93% won, Rs 222,186, worst -30,031; years at -20%: 2017 +76k, 2018 +7k, 2019 +42k, 2020 +18k, 2021 +79k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 94 | 94.7% | 73,766 | 56,972 | 1.59 | -30,081 | 0 |

By year (real): 2022 27,222, 2023 2,835, 2024 20,518, 2025 36,274, 2026 -13,082
Entry variants (real): skip/all 73,766, skip/one -26,923, next/all 3,835, next/one -37,243
Real prices found: 98%.

**Clear: NO.**

## weak breadth (160 development days, 184 final days)

Settings: 120. Passing development: **0**. Not clear.

## mixed breadth (434 development days, 336 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 166 trades, 95% won, Rs 237,985, worst -20,746; years at -20%: 2017 +98k, 2018 +53k, 2019 +29k, 2020 +34k, 2021 +24k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 9 | 100.0% | 18,006 | 15,926 | inf | 1,040 | 0 |

By year (real): 2022 12,536, 2023 0, 2024 0, 2025 0, 2026 5,469
Entry variants (real): skip/all 18,006, skip/one 16,605, next/all -33,423, next/one -41,852
Real prices found: 90%.

**Clear: NO.**

## narrow leadership (107 development days, 72 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 39 trades, 97% won, Rs 71,457, worst -4,844; years at -20%: 2017 +20k, 2018 +30k, 2019 +12k, 2020 +2k, 2021 +7k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 3 | 100.0% | 3,445 | 1,237 | inf | 1,038 | 0 |

By year (real): 2022 0, 2023 0, 2024 0, 2025 1,038, 2026 2,407
Entry variants (real): skip/all 3,445, skip/one 3,445, next/all -15,534, next/one -15,534
Real prices found: 75%.

**Clear: NO.**

## hidden strength (56 development days, 53 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 50 trades, 94% won, Rs 129,703, worst -2,194; years at -20%: 2017 +30k, 2018 +15k, 2019 +11k, 2020 +49k, 2021 +25k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 22 | 95.5% | 48,775 | 45,917 | 90.66 | -544 | 0 |

By year (real): 2022 33,415, 2023 0, 2024 5,980, 2025 3,383, 2026 5,997
Entry variants (real): skip/all 48,775, skip/one 38,315, next/all 69,185, next/one 48,580
Real prices found: 100%.

**Clear: NO.**

## many at the high (49 development days, 195 final days)

Settings: 120. Passing development: **14**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 42 trades, 100% won, Rs 110,165, worst 1,098; years at -20%: 2017 +28k, 2018 +39k, 2019 +23k, 2021 +19k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 58 | 96.6% | 78,210 | 68,874 | 2.74 | -30,081 | 0 |

By year (real): 2022 21,231, 2023 1,517, 2024 4,347, 2025 20,350, 2026 30,766
Entry variants (real): skip/all 78,210, skip/one 32,122, next/all 34,627, next/one 2,740
Real prices found: 100%.

Luck check (reported only): 16% of random same-size day sets earned as much.
Same trade as: quiet up / narrow range / rise streak / midcap leads / bank leads (put spread 3% / 500, expiry after next).

**Clear: YES - attach.**

## many at the low (70 development days, 205 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 45 trades, 96% won, Rs 31,724, worst -12,420; years at -20%: 2017 +10k, 2018 +6k, 2019 +8k, 2021 +5k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 57 | 98.2% | 8,088 | 21,926 | 1.41 | -19,553 | 0 |

By year (real): 2022 -7,984, 2023 468, 2024 4,282, 2025 2,335, 2026 8,988
Entry variants (real): skip/all 8,088, skip/one 7,801, next/all -7,066, next/one 10,943
Real prices found: 100%.

**Clear: NO.**

## median share up 1%+ (121 development days, 99 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 57 trades, 96% won, Rs 86,665, worst -28,140; years at -20%: 2017 +15k, 2018 +24k, 2020 +29k, 2021 +14k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 18 | 94.4% | 17,684 | 13,548 | 2.22 | -14,514 | 0 |

By year (real): 2022 12,842, 2023 0, 2024 6,061, 2025 4,631, 2026 -5,849
Entry variants (real): skip/all 17,684, skip/one 16,635, next/all 35,436, next/one 43,275
Real prices found: 100%.

**Clear: NO.**

## median share down 1%+ (124 development days, 114 final days)

Settings: 120. Passing development: **0**. Not clear.


# Round 14: volatility premium and stretch

## rich premium (349 development days, 191 final days)

Settings: 120. Passing development: **6**. Chosen: **put spread put 1.5% below, 300 pt spread, expiry after next** (development 61 trades, 100% won, Rs 21,735, worst 3; years at -20%: 2017 +4k, 2019 +16k, 2021 +2k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 144 | 84.0% | -75,824 | -94,535 | 0.76 | -18,619 | 0 |

By year (real): 2022 -16,649, 2023 -4,104, 2024 16,776, 2025 42,830, 2026 -114,678
Entry variants (real): skip/all -75,824, skip/one -29,946, next/all -33,957, next/one -28,860
Real prices found: 99%.

**Clear: NO.**

## thin premium (292 development days, 365 final days)

Settings: 120. Passing development: **14**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 230 trades, 96% won, Rs 575,590, worst -28,989; years at -20%: 2017 +44k, 2018 +186k, 2019 +89k, 2020 +116k, 2021 +140k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 176 | 89.2% | -39,706 | -17,484 | 0.90 | -30,243 | 0 |

By year (real): 2022 -148,284, 2023 0, 2024 35,908, 2025 35,013, 2026 37,656
Entry variants (real): skip/all -39,706, skip/one 31,486, next/all -82,332, next/one 33,161
Real prices found: 98%.

**Clear: NO.**

## VIX 10% below its average (174 development days, 179 final days)

Settings: 120. Passing development: **17**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 131 trades, 98% won, Rs 345,625, worst -11,288; years at -20%: 2017 +53k, 2018 +67k, 2019 +24k, 2020 +157k, 2021 +45k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 70 | 90.0% | 4,892 | -8,848 | 1.04 | -30,243 | 0 |

By year (real): 2022 -34,853, 2023 0, 2024 -14,654, 2025 16,024, 2026 38,374
Entry variants (real): skip/all 4,892, skip/one 22,534, next/all 28,352, next/one 38,845
Real prices found: 99%.

**Clear: NO.**

## VIX 10% above its average (174 development days, 168 final days)

Settings: 120. Passing development: **0**. Not clear.

## VIX 5-day fall 10%+ (151 development days, 145 final days)

Settings: 120. Passing development: **12**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 120 trades, 96% won, Rs 308,658, worst -14,922; years at -20%: 2017 +60k, 2018 +44k, 2019 +37k, 2020 +134k, 2021 +34k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 48 | 97.9% | 68,493 | 61,353 | 3.31 | -29,604 | 0 |

By year (real): 2022 13,359, 2023 1,575, 2024 10,392, 2025 13,203, 2026 29,964
Entry variants (real): skip/all 68,493, skip/one 54,249, next/all 82,319, next/one 63,970
Real prices found: 98%.

Luck check (reported only): 16% of random same-size day sets earned as much.
Same trade as: quiet up / narrow range / rise streak / midcap leads / bank leads (put spread 3% / 500, expiry after next).

**Clear: YES - attach.**

## VIX 5-day rise 10%+ (181 development days, 190 final days)

Settings: 120. Passing development: **0**. Not clear.

## tight 10 days (427 development days, 472 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 296 trades, 95% won, Rs 239,464, worst -12,723; years at -20%: 2017 +107k, 2018 +53k, 2019 +49k, 2020 +17k, 2021 +14k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 121 | 95.9% | -13,363 | -14,057 | 0.71 | -21,138 | 0 |

By year (real): 2022 -20,249, 2023 -3,848, 2024 10,013, 2025 12,045, 2026 -11,324
Entry variants (real): skip/all -13,363, skip/one -18,306, next/all -6,498, next/one -16,037
Real prices found: 100%.

**Clear: NO.**

## loose 10 days (131 development days, 89 final days)

Settings: 120. Passing development: **0**. Not clear.

## near the 20-day average (418 development days, 415 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 4.0% below, 400 pt spread, next expiry** (development 228 trades, 98% won, Rs 163,750, worst -12,003; years at -20%: 2017 +57k, 2018 +50k, 2019 +41k, 2020 +1k, 2021 +14k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 75 | 96.0% | -14,906 | -22,201 | 0.66 | -18,367 | 0 |

By year (real): 2022 -34,840, 2023 753, 2024 12,063, 2025 5,692, 2026 1,427
Entry variants (real): skip/all -14,906, skip/one 5,572, next/all -57,059, next/one -17,682
Real prices found: 100%.

**Clear: NO.**

## 3% above the 20-day average (169 development days, 113 final days)

Settings: 120. Passing development: **10**. Chosen: **put spread put 1.0% below, 500 pt spread, expiry after next** (development 101 trades, 91% won, Rs 75,926, worst -31,253; years at -20%: 2017 +10k, 2019 +13k, 2020 +57k, 2021 +27k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 81 | 79.0% | 35,389 | 24,864 | 1.14 | -29,131 | 0 |

By year (real): 2022 -22,598, 2023 34,050, 2024 -13,737, 2025 -23,110, 2026 60,785
Entry variants (real): skip/all 35,389, skip/one 35,730, next/all 56,761, next/one 36,844
Real prices found: 99%.

**Clear: NO.**


# Round 15: large-share day shape (48 shares)

## most above their open (125 development days, 182 final days)

Settings: 120. Passing development: **2**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 84 trades, 88% won, Rs 28,791, worst -14,084; years at -20%: 2017 +8k, 2018 +5k, 2019 +7k, 2020 +8k, 2021 +1k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 44 | 93.2% | -27,953 | -32,526 | 0.40 | -22,089 | 0 |

By year (real): 2022 2,243, 2023 0, 2024 1,331, 2025 -14,727, 2026 -16,800
Entry variants (real): skip/all -27,953, skip/one -31,010, next/all -10,906, next/one -22,625
Real prices found: 100%.

**Clear: NO.**

## most below their open (283 development days, 261 final days)

Settings: 120. Passing development: **0**. Not clear.

## calm spread (5 development days, 45 final days)

Settings: 120. Passing development: **0**. Not clear.

## wide spread (376 development days, 154 final days)

Settings: 120. Passing development: **0**. Not clear.

## many gapped up (791 development days, 611 final days)

Settings: 120. Passing development: **6**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 574 trades, 97% won, Rs 466,811, worst -23,204; years at -20%: 2017 +163k, 2018 +76k, 2019 +63k, 2020 +91k, 2021 +74k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 224 | 97.8% | 22,089 | 19,293 | 1.33 | -19,553 | 0 |

By year (real): 2022 21,083, 2023 4,070, 2024 16,172, 2025 11,716, 2026 -30,952
Entry variants (real): skip/all 22,089, skip/one 15,106, next/all 13,804, next/one 15,803
Real prices found: 100%.

**Clear: NO.**

## many gapped down (196 development days, 247 final days)

Settings: 120. Passing development: **0**. Not clear.

## many recovered (331 development days, 255 final days)

Settings: 120. Passing development: **0**. Not clear.

## top-heavy (278 development days, 179 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 106 trades, 94% won, Rs 115,892, worst -28,140; years at -20%: 2017 +23k, 2018 +15k, 2019 +20k, 2020 +21k, 2021 +36k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 10 | 90.0% | -5,517 | 18,329 | 0.78 | -25,015 | 0 |

By year (real): 2022 -12,701, 2023 0, 2024 5,938, 2025 0, 2026 1,246
Entry variants (real): skip/all -5,517, skip/one -5,517, next/all 19,632, next/one 13,767
Real prices found: 91%.

**Clear: NO.**

## broad-based (158 development days, 103 final days)

Settings: 120. Passing development: **0**. Not clear.


# Round 16: calendar, part 2

## Tuesday (249 development days, 240 final days)

Settings: 120. Passing development: **6**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 200 trades, 96% won, Rs 129,050, worst -21,957; years at -20%: 2017 +47k, 2018 +22k, 2019 +19k, 2020 +23k, 2021 +18k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 68 | 98.5% | 955 | -5,001 | 1.05 | -18,574 | 0 |

By year (real): 2022 -7,616, 2023 416, 2024 6,196, 2025 1,960, 2026 0
Entry variants (real): skip/all 955, skip/one 955, next/all 27,779, next/one 18,596
Real prices found: 100%.

**Clear: NO.**

## Wednesday (251 development days, 242 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 65 trades, 95% won, Rs 94,209, worst -20,887; years at -20%: 2017 +44k, 2018 +20k, 2019 +14k, 2020 +16k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 12 | 83.3% | -3,266 | -6,645 | 0.85 | -14,514 | 0 |

By year (real): 2022 1,588, 2023 0, 2024 0, 2025 0, 2026 -4,854
Entry variants (real): skip/all -3,266, skip/one -3,266, next/all 1,878, next/one 1,878
Real prices found: 100%.

**Clear: NO.**

## Thursday (249 development days, 243 final days)

Settings: 120. Passing development: **10**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 81 trades, 91% won, Rs 155,325, worst -29,168; years at -20%: 2017 +120k, 2018 +17k, 2019 +18k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 27 | 92.6% | 9,899 | 33,916 | 1.19 | -27,395 | 0 |

By year (real): 2022 0, 2023 0, 2024 0, 2025 0, 2026 9,899
Entry variants (real): skip/all 9,899, skip/one 7,451, next/all 5,279, next/one -28,501
Real prices found: 100%.

**Clear: NO.**

## monthly-expiry week (165 development days, 279 final days)

Settings: 120. Passing development: **13**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 126 trades, 95% won, Rs 274,379, worst -10,823; years at -20%: 2019 +55k, 2020 +103k, 2021 +116k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 104 | 97.1% | 212,807 | 190,957 | 12.12 | -12,224 | 0 |

By year (real): 2022 72,059, 2023 5,103, 2024 53,715, 2025 36,103, 2026 45,827
Entry variants (real): skip/all 212,807, skip/one 72,929, next/all 275,623, next/one 62,815
Real prices found: 98%.

Luck check (reported only): 0% of random same-size day sets earned as much.
Same trade as: quiet up / narrow range / rise streak / midcap leads / bank leads / many at the high / VIX 5-day fall (put spread 3% / 500, expiry after next).

**Clear: YES - attach.**

## week after the monthly expiry (166 development days, 278 final days)

Settings: 120. Passing development: **12**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 120 trades, 95% won, Rs 167,439, worst -29,663; years at -20%: 2019 +47k, 2020 +2k, 2021 +118k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 98 | 91.8% | 22,581 | 56,114 | 1.14 | -29,855 | 0 |

By year (real): 2022 9,570, 2023 10,206, 2024 30,684, 2025 2,114, 2026 -29,993
Entry variants (real): skip/all 22,581, skip/one -9,141, next/all -16,237, next/one -16,159
Real prices found: 96%.

**Clear: NO.**

## results season (430 development days, 426 final days)

Settings: 120. Passing development: **8**. Chosen: **put spread put 4.0% below, 500 pt spread, expiry after next** (development 309 trades, 96% won, Rs 595,939, worst -29,349; years at -20%: 2017 +193k, 2018 +62k, 2019 +101k, 2020 +163k, 2021 +77k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 83 | 94.0% | 11,148 | -11,748 | 1.09 | -30,662 | 0 |

By year (real): 2022 -65,409, 2023 5,602, 2024 14,562, 2025 20,967, 2026 35,426
Entry variants (real): skip/all 11,148, skip/one 38,611, next/all -12,520, next/one 37,042
Real prices found: 92%.

**Clear: NO.**

## outside results season (806 development days, 784 final days)

Settings: 120. Passing development: **0**. Not clear.

## quarter-end month (414 development days, 393 final days)

Settings: 120. Passing development: **3**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 253 trades, 96% won, Rs 146,196, worst -23,182; years at -20%: 2017 +23k, 2018 +88k, 2019 +4k, 2020 +13k, 2021 +18k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 88 | 92.0% | -12,464 | -15,979 | 0.77 | -16,184 | 0 |

By year (real): 2022 -13,965, 2023 369, 2024 -10,917, 2025 1,422, 2026 10,627
Entry variants (real): skip/all -12,464, skip/one 16,761, next/all 8,412, next/one 17,440
Real prices found: 100%.

**Clear: NO.**

## January (109 development days, 105 final days)

Settings: 120. Passing development: **1**. Chosen: **put spread put 2.0% below, 200 pt spread, next expiry** (development 41 trades, 100% won, Rs 4,731, worst 1; years at -20%: 2017 +2k, 2018 +1k, 2020 +1k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 59 | 91.5% | -8,814 | -9,820 | 0.78 | -11,826 | 0 |

By year (real): 2022 -13,083, 2023 4,532, 2024 -13,259, 2025 8,962, 2026 4,034
Entry variants (real): skip/all -8,814, skip/one 2,373, next/all -19,522, next/one 2,350
Real prices found: 100%.

**Clear: NO.**


# Round 17: sector index day shape

## Bank at its high (371 development days, 439 final days)

Settings: 120. Passing development: **12**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 311 trades, 93% won, Rs 520,574, worst -29,169; years at -20%: 2017 +293k, 2018 +12k, 2019 +117k, 2020 +55k, 2021 +44k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 127 | 94.5% | 89,133 | 92,675 | 1.62 | -30,994 | 0 |

By year (real): 2022 -2,675, 2023 2,751, 2024 21,700, 2025 42,372, 2026 24,985
Entry variants (real): skip/all 89,133, skip/one -23,207, next/all -36,028, next/one -47,590
Real prices found: 98%.

**Clear: NO.**

## Bank at its low (312 development days, 384 final days)

Settings: 120. Passing development: **8**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 127 trades, 94% won, Rs 188,266, worst -20,887; years at -20%: 2017 +88k, 2018 +47k, 2019 +37k, 2021 +8k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 13 | 100.0% | 23,297 | 19,757 | inf | 1,038 | 0 |

By year (real): 2022 5,815, 2023 0, 2024 1,312, 2025 3,069, 2026 13,100
Entry variants (real): skip/all 23,297, skip/one 19,794, next/all -10,298, next/one 10,419
Real prices found: 100%.

**Clear: NO.**

## Bank narrow range (202 development days, 293 final days)

Settings: 120. Passing development: **21**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 180 trades, 97% won, Rs 440,263, worst -29,255; years at -20%: 2017 +266k, 2018 +98k, 2019 +58k, 2021 +13k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 36 | 94.4% | 20,649 | 40,793 | 1.58 | -27,395 | 0 |

By year (real): 2022 16,279, 2023 1,280, 2024 6,050, 2025 15,900, 2026 -18,860
Entry variants (real): skip/all 20,649, skip/one 1,587, next/all 44,636, next/one 10,396
Real prices found: 97%.

**Clear: NO.**

## Bank wide range (324 development days, 136 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 151 trades, 93% won, Rs 93,610, worst -30,837; years at -20%: 2017 +13k, 2018 +4k, 2019 +12k, 2020 +10k, 2021 +55k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 29 | 89.7% | 4,395 | 24,853 | 1.08 | -25,015 | 0 |

By year (real): 2022 -7,370, 2023 1,436, 2024 9,181, 2025 3,700, 2026 -2,552
Entry variants (real): skip/all 4,395, skip/one 1,198, next/all 16,747, next/one -7,137
Real prices found: 100%.

**Clear: NO.**

## Midcap at its high (491 development days, 550 final days)

Settings: 120. Passing development: **12**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 398 trades, 94% won, Rs 714,978, worst -29,169; years at -20%: 2017 +335k, 2018 +28k, 2019 +106k, 2020 +105k, 2021 +141k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 169 | 92.9% | 35,892 | 51,015 | 1.13 | -31,342 | 0 |

By year (real): 2022 -43,192, 2023 5,881, 2024 31,479, 2025 45,501, 2026 -3,777
Entry variants (real): skip/all 35,892, skip/one 18,106, next/all -157,521, next/one -3,168
Real prices found: 99%.

**Clear: NO.**

## Midcap at its low (379 development days, 357 final days)

Settings: 120. Passing development: **4**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 138 trades, 95% won, Rs 194,824, worst -20,887; years at -20%: 2017 +67k, 2018 +20k, 2019 +39k, 2020 +44k, 2021 +25k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 18 | 94.4% | 3,054 | -1,135 | 1.10 | -30,177 | 0 |

By year (real): 2022 -11,469, 2023 0, 2024 2,690, 2025 0, 2026 11,833
Entry variants (real): skip/all 3,054, skip/one -3,218, next/all -459, next/one 15,031
Real prices found: 100%.

**Clear: NO.**

## IT up 1%+ (235 development days, 232 final days)

Settings: 120. Passing development: **5**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 174 trades, 97% won, Rs 120,524, worst -23,386; years at -20%: 2017 +31k, 2018 +3k, 2019 +16k, 2020 +45k, 2021 +27k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 96 | 97.9% | 38,615 | 33,119 | 4.23 | -7,436 | 0 |

By year (real): 2022 28,029, 2023 1,947, 2024 5,038, 2025 4,266, 2026 -665
Entry variants (real): skip/all 38,615, skip/one 24,344, next/all 57,802, next/one 12,880
Real prices found: 100%.

Luck check (reported only): 6% of random same-size day sets earned as much.
Same trade as: 3 days before expiry / Monday / uptrend / VIX 12-16 (put spread 3% / 400, nearest expiry).

**Clear: YES - attach.**

## IT down 1%+ (173 development days, 222 final days)

Settings: 120. Passing development: **0**. Not clear.

## Bank and Midcap up 0.5%+ (258 development days, 221 final days)

Settings: 120. Passing development: **9**. Chosen: **put spread put 4.0% below, 500 pt spread, expiry after next** (development 186 trades, 94% won, Rs 266,534, worst -30,044; years at -20%: 2017 +109k, 2018 +33k, 2019 +21k, 2020 +47k, 2021 +57k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 55 | 92.7% | 21,040 | 6,394 | 1.27 | -28,210 | 0 |

By year (real): 2022 14,768, 2023 1,111, 2024 12,231, 2025 12,603, 2026 -19,674
Entry variants (real): skip/all 21,040, skip/one -24,194, next/all -3,829, next/one -16,907
Real prices found: 95%.

**Clear: NO.**

## Bank and Midcap down 0.5%+ (213 development days, 186 final days)

Settings: 120. Passing development: **0**. Not clear.


## Rounds 9-17 verdict (1 Dec 2026)

Owner: attach at least 10 NEW situations, strictly within the rules. 9 rounds, 89 situations tested; 10 passed the
full clear rule (incl. profit in both 2022-24 and 2025-26) and are attached as "tested" (paper, not approved):

| Round | Situation | Trade | Real 2022 - Nov 2026 | Luck check |
|---|---|---|---|---|
| 9 | Midcap leads (Midcap 100 move >= NIFTY's + 0.5) | A | 82 trades, 92.7%, Rs +110,488, PF 2.74 | 5% |
| 9 | Bank leads (Bank move >= NIFTY's + 0.5) | A | 88 trades, 95.5%, Rs +125,736, PF 3.11 | 2% |
| 10 | 3 trading days before expiry | B | 164 trades, 97.6%, Rs +26,075, PF 1.54 | 24% |
| 10 | Monday | B | 115 trades, 99.1%, Rs +32,270, PF 2.29 | 18% |
| 11 | Uptrend (above 50- and 200-day averages) | B | 195 trades, 98.5%, Rs +45,814, PF 3.98 | 11% |
| 11 | VIX 12-16 | B | 195 trades, 99.0%, Rs +38,497, PF 5.11 | 21% |
| 13 | Many at the high (half the 48 large shares near their high) | A | 58 trades, 96.6%, Rs +78,210, PF 2.74 | 16% |
| 14 | VIX 5-day fall 10%+ | A | 48 trades, 97.9%, Rs +68,493, PF 3.31 | 16% |
| 16 | Monthly-expiry week (trade on next month's first weekly) | A | 104 trades, 97.1%, Rs +212,807, PF 12.12 | 0% |
| 17 | Nifty IT up 1%+ | B | 96 trades, 97.9%, Rs +38,615, PF 4.23 | 6% |

Trade A = put spread 3% below / 500 points, expiry after next. Trade B = put spread 3% / 400, nearest expiry.
Rounds 12 (the day after) and 15 (large-share day shape) attached nothing.

**Honest reading.**
- Ten situations, but only TWO trades: all are far put spreads on calm or rising markets. They are ways to pick
  better days for one edge, not ten edges. On a day several fit, the check prints ONE TRADE.
- The luck check: random days with the same trade earned as much 0-24% of the time. The situations with 15%+
  (3 days before expiry, Monday, VIX 12-16, many at the high, VIX 5-day fall) add the least over the bare trade.
- 89 situations tested on the same 2022-26 real prices: about one pass in nine. Some passes are likely luck; the
  live paper record decides. A falling or fearful market still has nothing clear: stand aside.
- Live facts not yet checked against Kotak: the index names for Midcap 100, Bank and IT (a failed quote = the fact
  is unknown = the card does not fit). Many at the high needs 48 share quotes at 15:05 (about one minute).

# Round 18: bearish days with context

## bearish in an uptrend (161 development days, 149 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 62 trades, 89% won, Rs 65,580, worst -17,263; years at -20%: 2018 +5k, 2019 +21k, 2020 +7k, 2021 +25k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 10 | 100.0% | 17,583 | 14,379 | inf | 1,073 | 0 |

By year (real): 2022 8,259, 2023 0, 2024 7,293, 2025 2,031, 2026 0
Entry variants (real): skip/all 17,583, skip/one 17,583, next/all 20,478, next/one 28,499
Real prices found: 100%.

**Clear: NO.**

## bearish in a downtrend (55 development days, 82 final days)

Settings: 120. Passing development: **3**. Chosen: **call buy call 0.0% above, expiry after next** (development 43 trades, 53% won, Rs 190,279, worst -28,501; years at -20%: 2018 +142k, 2019 +47k, 2020 +1k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 65 | 30.8% | -118,869 | -123,096 | 0.83 | -28,140 | 0 |

By year (real): 2022 90,035, 2023 -6,420, 2024 -17,007, 2025 3,323, 2026 -188,800
Entry variants (real): skip/all -118,869, skip/one 54,511, next/all 54,783, next/one 156,106
Real prices found: 100%.

**Clear: NO.**

## bearish, VIX 12-16 (111 development days, 139 final days)

Settings: 120. Passing development: **5**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 77 trades, 94% won, Rs 46,250, worst -12,420; years at -20%: 2018 +18k, 2019 +13k, 2020 +3k, 2021 +4k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 55 | 100.0% | 19,653 | 13,647 | inf | 5 | 0 |

By year (real): 2022 598, 2023 2,196, 2024 7,510, 2025 7,109, 2026 2,240
Entry variants (real): skip/all 19,653, skip/one 12,599, next/all 29,749, next/one 16,697
Real prices found: 100%.

Luck check (reported only): 28% of random same-size day sets earned as much.
Same trade as: 3 days before expiry / Monday / uptrend / VIX 12-16 / IT up (put spread 3% / 400, nearest expiry).

**Clear: YES - attach.**

## bearish, VIX 20+ (89 development days, 37 final days)

Settings: 120. Passing development: **0**. Not clear.

## bearish in the monthly-expiry week (56 development days, 91 final days)

Settings: 120. Passing development: **9**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 39 trades, 90% won, Rs 83,321, worst -9,502; years at -20%: 2019 +12k, 2020 +33k, 2021 +38k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 44 | 97.7% | 93,907 | 86,343 | 15.74 | -6,371 | 0 |

By year (real): 2022 40,343, 2023 2,742, 2024 17,033, 2025 15,056, 2026 18,733
Entry variants (real): skip/all 93,907, skip/one 56,207, next/all 121,773, next/one 59,712
Real prices found: 98%.

Luck check (reported only): 0% of random same-size day sets earned as much.
Same trade as: quiet up / narrow range / rise streak / midcap leads / bank leads / many at the high / VIX 5-day fall / monthly-expiry week (put spread 3% / 500, expiry after next).

**Clear: YES - attach.**

## bearish Monday (78 development days, 70 final days)

Settings: 120. Passing development: **0**. Not clear.

## bearish, 3 days before expiry (62 development days, 74 final days)

Settings: 120. Passing development: **0**. Not clear.

## bearish, Midcap holds up (76 development days, 74 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 58 trades, 91% won, Rs 105,074, worst -28,592; years at -20%: 2018 +16k, 2019 +7k, 2020 +25k, 2021 +45k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 28 | 85.7% | 22,719 | 36,052 | 1.63 | -17,745 | 0 |

By year (real): 2022 4,555, 2023 0, 2024 -4,571, 2025 7,840, 2026 14,895
Entry variants (real): skip/all 22,719, skip/one 6,133, next/all 4,094, next/one -9,158
Real prices found: 93%.

**Clear: NO.**

## bearish, Bank drags (101 development days, 53 final days)

Settings: 120. Passing development: **0**. Not clear.

## bearish, many at the low (35 development days, 120 final days)

Settings: 120. Passing development: **2**. Chosen: **call spread call 3.0% above, 400 pt spread, expiry after next** (development 31 trades, 94% won, Rs 23,679, worst -23,034; years at -20%: 2018 +20k, 2019 +11k, 2021 +8k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 83 | 91.6% | 48,841 | 38,189 | 2.26 | -15,888 | 0 |

By year (real): 2022 4,795, 2023 -16,751, 2024 18,910, 2025 15,353, 2026 26,535
Entry variants (real): skip/all 48,841, skip/one 33,348, next/all 55,056, next/one 44,688
Real prices found: 95%.

Luck check (reported only): 7% of random same-size day sets earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## bearish, VIX 5-day fall 10%+ (47 development days, 42 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 30 trades, 97% won, Rs 40,780, worst -34; years at -20%: 2018 +7k, 2019 +2k, 2020 +27k, 2021 +5k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 20 | 100.0% | 13,852 | 11,731 | inf | 2 | 0 |

By year (real): 2022 8,066, 2023 270, 2024 15, 2025 350, 2026 5,152
Entry variants (real): skip/all 13,852, skip/one 13,852, next/all 16,478, next/one 17,272
Real prices found: 100%.

**Clear: NO.**

## bearish, recovering close (5 development days, 13 final days)

Settings: 120. Passing development: **0**. Not clear.

## bearish, IT up 1%+ (16 development days, 10 final days)

Settings: 120. Passing development: **0**. Not clear.


# Round 19: what kind of fall

## mild fall (147 development days, 158 final days)

Settings: 120. Passing development: **0**. Not clear.

## medium fall (113 development days, 118 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 52 trades, 90% won, Rs 68,570, worst -20,887; years at -20%: 2017 +17k, 2018 +3k, 2019 +21k, 2020 +12k, 2021 +16k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 10 | 100.0% | 16,609 | 14,367 | inf | 1,073 | 0 |

By year (real): 2022 7,997, 2023 0, 2024 1,312, 2025 2,031, 2026 5,268
Entry variants (real): skip/all 16,609, skip/one 16,609, next/all 40,285, next/one 36,486
Real prices found: 100%.

**Clear: NO.**

## sharp fall (64 development days, 48 final days)

Settings: 120. Passing development: **0**. Not clear.

## fall, weak breadth (153 development days, 176 final days)

Settings: 120. Passing development: **0**. Not clear.

## fall, Bank and Midcap down 0.5%+ (193 development days, 172 final days)

Settings: 120. Passing development: **0**. Not clear.

## first fall after 2+ up closes (70 development days, 80 final days)

Settings: 120. Passing development: **5**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 45 trades, 96% won, Rs 52,124, worst -2,836; years at -20%: 2017 +11k, 2018 +4k, 2019 +8k, 2020 +18k, 2021 +12k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 35 | 100.0% | 21,778 | 18,096 | inf | 5 | 0 |

By year (real): 2022 8,513, 2023 343, 2024 5,236, 2025 1,358, 2026 6,327
Entry variants (real): skip/all 21,778, skip/one 21,778, next/all 26,335, next/one 24,277
Real prices found: 100%.

Luck check (reported only): 1% of random same-size day sets earned as much.
Same trade as: 3 days before expiry / Monday / uptrend / VIX 12-16 / IT up (put spread 3% / 400, nearest expiry).

**Clear: YES - attach.**

## fall near the 52-week high (87 development days, 69 final days)

Settings: 120. Passing development: **0**. Not clear.

## fall, VIX up 7%+ (75 development days, 68 final days)

Settings: 120. Passing development: **0**. Not clear.

## calm fall (VIX up 3% or less) (161 development days, 165 final days)

Settings: 120. Passing development: **0**. Not clear.

## fall after a 5-day fall of 2%+ (46 development days, 45 final days)

Settings: 120. Passing development: **0**. Not clear.


## Rounds 18-19 verdict: bearish days (1 Dec 2026)

23 bearish-day situations tested. Attached ("tested", paper only):

| Round | Bearish-day situation | Trade | Real 2022 - Nov 2026 | Luck check |
|---|---|---|---|---|
| 18 | Many at the low (half the 48 large shares within 0.5% of their day low) | **C: call spread 3% above / 400, expiry after next** | 83 trades, 91.6%, Rs +48,841 (2 pts +38,189), PF 2.26, worst -15,888 | 7% |
| 19 | First fall after 2+ up closes | B: put spread 3% / 400, nearest expiry | 35 trades, 100%, Rs +21,778 (2 pts +18,096), no losing trade | 1% |

Also clear, but NOT new cards (subsets of attached cards, same days and same trade): bearish + VIX 12-16 (trade B,
55 trades, 100% won, Rs +19,653, luck 28%) and bearish + monthly-expiry week (trade A, 44 trades, 97.7%, Rs
+93,907, luck 0%). They show the existing VIX 12-16 and monthly-expiry week cards also hold on bearish days.

Not clear: bearish in an uptrend / downtrend, VIX 20+, Monday, 3 days before expiry, Midcap holds up, Bank drags,
VIX 5-day fall, recovering close, IT up; mild / medium / sharp fall, weak breadth, Bank and Midcap down, near the
52-week high, VIX up 7%+, calm fall, after a 5-day fall. **Honest limits:** the call spread's development rested on
31 trades in 3 counted years (thin); "first fall" is a put-selling trade on a dip, not a bet on further falls. On
other bearish days: stand aside.

# Round 20: sideways days with context

## sideways in an uptrend (83 development days, 87 final days)

Settings: 120. Passing development: **1**. Chosen: **call spread call 3.0% above, 500 pt spread, expiry after next** (development 58 trades, 86% won, Rs 62,912, worst -20,525; years at -20%: 2018 +13k, 2019 +20k, 2020 +15k, 2021 +29k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 11 | 100.0% | 16,662 | 12,469 | inf | 1,001 | 0 |

By year (real): 2022 8,214, 2023 0, 2024 6,574, 2025 1,874, 2026 0
Entry variants (real): skip/all 16,662, skip/one 13,968, next/all 14,729, next/one 5,589
Real prices found: 85%.

**Clear: NO.**

## sideways in a downtrend (11 development days, 22 final days)

Settings: 120. Passing development: **0**. Not clear.

## sideways, VIX 12-16 (55 development days, 69 final days)

Settings: 120. Passing development: **1**. Chosen: **call spread call 3.0% above, 500 pt spread, expiry after next** (development 37 trades, 73% won, Rs -46,997, worst -28,308; years at -20%: 2018 +9k, 2019 +11k, 2021 +3k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 8 | 100.0% | 10,800 | 5,095 | inf | 1,018 | 0 |

By year (real): 2022 0, 2023 0, 2024 7,692, 2025 3,108, 2026 0
Entry variants (real): skip/all 10,800, skip/one 10,800, next/all 21,915, next/one 15,293
Real prices found: 100%.

**Clear: NO.**

## sideways, VIX 16+ (50 development days, 36 final days)

Settings: 120. Passing development: **5**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 31 trades, 97% won, Rs 18,006, worst -7,408; years at -20%: 2019 +4k, 2020 +8k, 2021 +7k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 15 | 100.0% | 6,612 | 4,881 | inf | 18 | 0 |

By year (real): 2022 4,065, 2023 865, 2024 218, 2025 216, 2026 1,247
Entry variants (real): skip/all 6,612, skip/one 6,581, next/all -9,991, next/one -10,999
Real prices found: 100%.

**Clear: NO.**

## sideways in the monthly-expiry week (14 development days, 34 final days)

Settings: 120. Passing development: **0**. Not clear.

## sideways, 3+ days before expiry (118 development days, 80 final days)

Settings: 120. Passing development: **4**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 60 trades, 93% won, Rs 69,045, worst -20,746; years at -20%: 2017 +56k, 2018 +11k, 2021 +8k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 4 | 100.0% | 6,129 | 3,794 | inf | 1,037 | 0 |

By year (real): 2022 3,955, 2023 0, 2024 1,136, 2025 1,038, 2026 0
Entry variants (real): skip/all 6,129, skip/one 6,129, next/all -37,441, next/one -38,480
Real prices found: 100%.

**Clear: NO.**

## sideways, 1-2 days before expiry (39 development days, 66 final days)

Settings: 120. Passing development: **0**. Not clear.

## sideways, mixed breadth (120 development days, 102 final days)

Settings: 120. Passing development: **2**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 52 trades, 92% won, Rs 47,008, worst -20,746; years at -20%: 2017 +48k, 2018 +7k, 2021 +6k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 1 | 100.0% | 2,918 | 2,788 | inf | 2,918 | 0 |

By year (real): 2022 2,918, 2023 0, 2024 0, 2025 0, 2026 0
Entry variants (real): skip/all 2,918, skip/one 2,918, next/all -42,293, next/one -42,293
Real prices found: 100%.

**Clear: NO.**

## sideways after 2+ up closes (67 development days, 44 final days)

Settings: 120. Passing development: **13**. Chosen: **put spread put 4.0% below, 500 pt spread, expiry after next** (development 48 trades, 96% won, Rs 88,090, worst -11,130; years at -20%: 2017 +45k, 2018 +10k, 2019 +9k, 2020 +11k, 2021 +13k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 5 | 100.0% | 8,849 | 8,199 | inf | 1,228 | 0 |

By year (real): 2022 5,470, 2023 0, 2024 3,379, 2025 0, 2026 0
Entry variants (real): skip/all 8,849, skip/one 8,849, next/all 12,603, next/one 10,474
Real prices found: 83%.

**Clear: NO.**

## sideways after a fall (24 development days, 28 final days)

Settings: 120. Passing development: **0**. Not clear.

## sideways, narrow range (51 development days, 53 final days)

Settings: 120. Passing development: **1**. Chosen: **put spread put 4.0% below, 400 pt spread, expiry after next** (development 44 trades, 98% won, Rs 58,792, worst -11,899; years at -20%: 2017 +52k, 2018 +0k, 2019 +4k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 26 | 96.2% | 5,414 | 2,634 | 3.08 | -2,598 | 0 |

By year (real): 2022 360, 2023 -2,528, 2024 5,318, 2025 883, 2026 1,381
Entry variants (real): skip/all 5,414, skip/one 4,287, next/all 1,340, next/one 297
Real prices found: 100%.

**Clear: NO.**

## sideways, wide range (33 development days, 27 final days)

Settings: 120. Passing development: **0**. Not clear.

## flat-ish day (within 0.25%) (327 development days, 335 final days)

Settings: 120. Passing development: **4**. Chosen: **put spread put 4.0% below, 500 pt spread, expiry after next** (development 245 trades, 96% won, Rs 373,024, worst -29,824; years at -20%: 2017 +213k, 2018 +15k, 2019 +55k, 2020 +25k, 2021 +64k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 43 | 90.7% | -6,985 | -15,522 | 0.92 | -30,720 | 0 |

By year (real): 2022 -47,225, 2023 1,111, 2024 9,628, 2025 7,965, 2026 21,535
Entry variants (real): skip/all -6,985, skip/one -36,953, next/all -15,805, next/one -52,297
Real prices found: 90%.

**Clear: NO.**


# Round 21: sideways market over several days

## 5-day span within 1.5% (508 development days, 559 final days)

Settings: 120. Passing development: **3**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 319 trades, 91% won, Rs 129,478, worst -18,347; years at -20%: 2017 +52k, 2018 +21k, 2019 +31k, 2020 +16k, 2021 +10k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 89 | 95.5% | -33,426 | -35,601 | 0.37 | -25,694 | 0 |

By year (real): 2022 5,033, 2023 1,303, 2024 2,735, 2025 -15,316, 2026 -27,180
Entry variants (real): skip/all -33,426, skip/one -32,682, next/all -32,792, next/one -21,094
Real prices found: 100%.

**Clear: NO.**

## 5-day net change within 0.5% (242 development days, 225 final days)

Settings: 120. Passing development: **12**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 210 trades, 94% won, Rs 404,159, worst -29,155; years at -20%: 2017 +189k, 2018 +42k, 2019 +82k, 2020 +63k, 2021 +29k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 76 | 89.5% | -601 | -11 | 1.00 | -29,863 | 0 |

By year (real): 2022 -87,529, 2023 1,318, 2024 18,571, 2025 40,806, 2026 26,233
Entry variants (real): skip/all -601, skip/one -32,164, next/all 15,254, next/one -43,506
Real prices found: 97%.

**Clear: NO.**

## 10-day net change within 1% (329 development days, 331 final days)

Settings: 120. Passing development: **7**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 239 trades, 96% won, Rs 187,383, worst -20,899; years at -20%: 2017 +63k, 2018 +31k, 2019 +46k, 2020 +20k, 2021 +27k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 109 | 96.3% | 738 | -94 | 1.02 | -18,574 | 0 |

By year (real): 2022 -7,744, 2023 -4,036, 2024 11,014, 2025 9,918, 2026 -8,414
Entry variants (real): skip/all 738, skip/one -3,150, next/all 5,311, next/one -7,729
Real prices found: 100%.

**Clear: NO.**

## 20-day net change within 1.5% (369 development days, 396 final days)

Settings: 120. Passing development: **9**. Chosen: **put spread put 3.0% below, 500 pt spread, next expiry** (development 150 trades, 95% won, Rs 245,784, worst -12,454; years at -20%: 2017 +80k, 2018 +68k, 2019 +57k, 2020 +19k, 2021 +22k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 14 | 100.0% | 25,992 | 20,483 | inf | 1,007 | 0 |

By year (real): 2022 13,835, 2023 1,436, 2024 3,200, 2025 2,716, 2026 4,805
Entry variants (real): skip/all 25,992, skip/one 23,223, next/all 42,309, next/one 36,797
Real prices found: 93%.

**Clear: NO.**

## two flat days in a row (94 development days, 101 final days)

Settings: 120. Passing development: **3**. Chosen: **put spread put 2.5% below, 300 pt spread, expiry after next** (development 43 trades, 95% won, Rs -25,005, worst -19,386; years at -20%: 2017 +8k, 2019 +3k, 2021 +1k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 82 | 86.6% | -60,567 | -71,131 | 0.52 | -18,850 | 0 |

By year (real): 2022 -25,421, 2023 -30,952, 2024 -2,955, 2025 12,884, 2026 -14,122
Entry variants (real): skip/all -60,567, skip/one -53,738, next/all -53,657, next/one -50,472
Real prices found: 100%.

**Clear: NO.**

## 3 of the last 5 days flat (171 development days, 184 final days)

Settings: 120. Passing development: **8**. Chosen: **put spread put 4.0% below, 500 pt spread, expiry after next** (development 147 trades, 97% won, Rs 245,119, worst -25,316; years at -20%: 2017 +167k, 2018 +10k, 2019 +39k, 2021 +25k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 21 | 95.2% | 33,511 | 26,077 | 123.57 | -273 | 0 |

By year (real): 2022 19,834, 2023 0, 2024 1,055, 2025 6,376, 2026 6,246
Entry variants (real): skip/all 33,511, skip/one 11,871, next/all 40,908, next/one 12,538
Real prices found: 78%.

**Clear: NO.**

## inside day (115 development days, 125 final days)

Settings: 120. Passing development: **3**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 74 trades, 93% won, Rs 42,469, worst -7,635; years at -20%: 2017 +6k, 2018 +11k, 2019 +9k, 2020 +11k, 2021 +5k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 32 | 93.8% | 552 | 1,166 | 1.05 | -6,827 | 0 |

By year (real): 2022 -9,014, 2023 0, 2024 5,151, 2025 1,495, 2026 2,919
Entry variants (real): skip/all 552, skip/one 138, next/all -12,984, next/one -15,090
Real prices found: 100%.

**Clear: NO.**

## low realised volatility (454 development days, 472 final days)

Settings: 120. Passing development: **2**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 279 trades, 92% won, Rs 117,165, worst -18,347; years at -20%: 2017 +84k, 2018 +1k, 2019 +17k, 2020 +6k, 2021 +10k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 46 | 97.8% | -11,501 | -15,112 | 0.41 | -19,658 | 0 |

By year (real): 2022 1,162, 2023 0, 2024 4,020, 2025 -18,587, 2026 1,905
Entry variants (real): skip/all -11,501, skip/one -13,626, next/all -2,268, next/one 8,819
Real prices found: 100%.

**Clear: NO.**

## low realised volatility and VIX 12-16 (280 development days, 194 final days)

Settings: 120. Passing development: **4**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 196 trades, 96% won, Rs 114,080, worst -18,996; years at -20%: 2017 +79k, 2018 +14k, 2019 +9k, 2021 +10k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 61 | 96.7% | 5,291 | 6,018 | 1.56 | -6,473 | 0 |

By year (real): 2022 452, 2023 652, 2024 -98, 2025 2,204, 2026 2,081
Entry variants (real): skip/all 5,291, skip/one 2,105, next/all 15,571, next/one 3,641
Real prices found: 100%.

Luck check (reported only): 57% of random same-size day sets earned as much.
Same trade as: 3 days before expiry / Monday / uptrend / VIX 12-16 / IT up (put spread 3% / 400, nearest expiry).

**Clear: YES - attach.**

## 20-day span under 4% (407 development days, 422 final days)

Settings: 120. Passing development: **4**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 257 trades, 93% won, Rs 176,957, worst -9,395; years at -20%: 2017 +84k, 2018 +38k, 2019 +48k, 2020 +5k, 2021 +2k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 55 | 96.4% | 666 | 2,221 | 1.08 | -5,705 | 0 |

By year (real): 2022 808, 2023 2,847, 2024 2,173, 2025 1,346, 2026 -6,508
Entry variants (real): skip/all 666, skip/one 3,336, next/all 10,397, next/one 5,905
Real prices found: 100%.

**Clear: NO.**


## Rounds 20-21 verdict: sideways (1 Dec 2026)

23 sideways situations tested (13 sideways-day + context, 10 range-bound market). **No new card.**
- Round 20: most sideways-day situations had too few real trades (sideways days are rare, and the Rs 31,500 cap
  skips far spreads whose credit is small in calm years). Flat-ish day (within 0.25%) lost money.
- Round 21: one pass, low realised volatility + VIX 12-16 (61 trades, 96.7%, Rs +5,291), but it is a subset of the
  attached VIX 12-16 card with the same trade, and its luck check was 57% (random days did as well): evidence only.
- Iron condors, put / call spreads and bought options were all in the grid; none held on sideways days.
- **Coverage instead:** on 92% of the 146 sideways days of 2022 - Nov 2026, at least one ATTACHED card's day
  condition holds (uptrend 60%, VIX 12-16 47%, narrow range 36%, monthly-expiry week 23%, 3 days to expiry 21%,
  Monday 18%), so the tool is not idle on sideways days; it simply has no sideways-only trade.
- The loop stops for sideways: two rounds, no new kind left in the data that is not a subset of an attached card.

# Round 22: sideways trade shapes (iron butterfly, tight iron condor)

## sideways day (158 development days, 146 final days)

Settings: 22. Passing development: **0**. Not clear.

## flat-ish day (327 development days, 335 final days)

Settings: 22. Passing development: **0**. Not clear.

## 5-day span within 1.5% (508 development days, 559 final days)

Settings: 22. Passing development: **0**. Not clear.

## 10-day net change within 1% (329 development days, 331 final days)

Settings: 22. Passing development: **0**. Not clear.

## low realised volatility (454 development days, 472 final days)

Settings: 22. Passing development: **0**. Not clear.

## 3 of the last 5 days flat (171 development days, 184 final days)

Settings: 22. Passing development: **0**. Not clear.

## inside day (115 development days, 125 final days)

Settings: 22. Passing development: **0**. Not clear.

## sideways day in an uptrend (83 development days, 87 final days)

Settings: 22. Passing development: **0**. Not clear.

## sideways day, mixed breadth (120 development days, 102 final days)

Settings: 22. Passing development: **0**. Not clear.


## Round 22 verdict: sideways trade shapes (1 Dec 2026)

Iron butterflies (at the money, wings 200-400) and tight iron condors (0.5-1% away, wings 200-300), on 9 sideways
situations: **nothing passed development**. Checked against real prices to rule out an estimate problem (flat-ish
days, 2022 - Nov 2026, real): butterfly 300 wings, nearest expiry: 260 trades, 48% won, Rs -81,988, PF 0.89;
butterfly 400, expiry after next: 259 trades, 37% won, Rs -488,010, PF 0.61; condor 1% / 1%, 300 wings: 251 trades,
78% won, Rs -10,763, PF 0.98. **Reading:** a flat day does not predict a flat week; the near-the-money trades are
priced for the move that usually comes. No sideways-only card; the sideways loop stays stopped.

**Correction (1 Dec 2026):** the "92% of sideways days" above counts days where an attached card's DAY CONDITION
held. A trade was actually taken (credit positive, loss within the cap, real price found) on only **32%** of
sideways days (`docs/SITUATION_FREQUENCY.md`).

# Round 23: the leftover days, every direction

## leftover mild up (25 development days, 116 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover mild down (26 development days, 120 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover sideways (26 development days, 100 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover bearish (74 development days, 132 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover bullish (69 development days, 73 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover mild down, above the 200-day average (20 development days, 88 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover mild down, below the 200-day average (6 development days, 32 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover bearish, above the 200-day average (53 development days, 86 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover bearish, VIX 16+ (48 development days, 40 final days)

Settings: 142. Passing development: **0**. Not clear.

## leftover calm, VIX under 12 (3 development days, 127 final days)

Settings: 142. Passing development: **0**. Not clear.

## every leftover day (220 development days, 541 final days)

Settings: 142. Passing development: **1**. Chosen: **call spread call 2.5% above, 300 pt spread, expiry after next** (development 31 trades, 100% won, Rs 8,005, worst 8; years at -20%: 2019 +6k, 2020 +1k, 2021 +1k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 263 | 92.4% | -21,653 | -48,661 | 0.89 | -19,183 | 0 |

By year (real): 2022 2,831, 2023 -51,379, 2024 -1,902, 2025 2,862, 2026 25,934
Entry variants (real): skip/all -21,653, skip/one -41,581, next/all -66,759, next/one -77,789
Real prices found: 99%.

**Clear: NO.**


# Round 24: VIX levels with the full history

## VIX under 11 (22 development days, 101 final days)

Settings: 142. Passing development: **0**. Not clear.

## VIX 11-12 (108 development days, 182 final days)

Settings: 142. Passing development: **0**. Not clear.

## VIX under 12 (130 development days, 283 final days)

Settings: 142. Passing development: **0**. Not clear.

## VIX 12-13 (127 development days, 147 final days)

Settings: 142. Passing development: **2**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 84 trades, 98% won, Rs 59,509, worst -18,996; years at -20%: 2017 +27k, 2018 +30k, 2019 +0k, 2021 +2k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 38 | 97.4% | -1,244 | 1,927 | 0.81 | -6,473 | 0 |

By year (real): 2022 0, 2023 910, 2024 -5,090, 2025 930, 2026 2,006
Entry variants (real): skip/all -1,244, skip/one -2,424, next/all -10,587, next/one -101
Real prices found: 100%.

**Clear: NO.**

## VIX under 13 (257 development days, 430 final days)

Settings: 142. Passing development: **2**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 182 trades, 97% won, Rs 143,260, worst -18,996; years at -20%: 2017 +110k, 2018 +30k, 2019 +1k, 2021 +2k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 74 | 97.3% | -4,591 | 2,736 | 0.63 | -6,473 | 0 |

By year (real): 2022 0, 2023 -4,673, 2024 -4,972, 2025 1,694, 2026 3,359
Entry variants (real): skip/all -4,591, skip/one -6,229, next/all -21,582, next/one -4,874
Real prices found: 100%.

**Clear: NO.**

## VIX 13-14 (152 development days, 168 final days)

Settings: 142. Passing development: **1**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 106 trades, 92% won, Rs 74,214, worst -12,723; years at -20%: 2017 +61k, 2018 +8k, 2019 +2k, 2020 +2k, 2021 +2k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 64 | 98.4% | 11,381 | 5,725 | 4.93 | -2,898 | 0 |

By year (real): 2022 141, 2023 877, 2024 1,452, 2025 5,151, 2026 3,761
Entry variants (real): skip/all 11,381, skip/one 5,887, next/all 3,146, next/one 3,688
Real prices found: 100%.

Luck check (reported only): 45% of random same-size day sets earned as much.
Same trade as: 3 days before expiry / Monday / uptrend / VIX 12-16 / IT up (put spread 3% / 400, nearest expiry).

**Clear: YES - attach.**

## VIX 14-16 (250 development days, 239 final days)

Settings: 142. Passing development: **8**. Chosen: **put spread put 3.0% below, 400 pt spread, next expiry** (development 180 trades, 98% won, Rs 156,780, worst -15,380; years at -20%: 2017 +59k, 2018 +43k, 2019 +39k, 2020 +3k, 2021 +13k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 93 | 100.0% | 28,359 | 18,423 | inf | 2 | 0 |

By year (real): 2022 898, 2023 2,411, 2024 15,002, 2025 4,922, 2026 5,126
Entry variants (real): skip/all 28,359, skip/one 21,546, next/all 54,621, next/one 24,557
Real prices found: 100%.

Luck check (reported only): 20% of random same-size day sets earned as much.
Same trade as: 3 days before expiry / Monday / uptrend / VIX 12-16 / IT up (put spread 3% / 400, nearest expiry).

**Clear: YES - attach.**

## VIX 16-18 (165 development days, 130 final days)

Settings: 142. Passing development: **6**. Chosen: **call spread call 3.0% above, 500 pt spread, expiry after next** (development 124 trades, 86% won, Rs 113,777, worst -23,205; years at -20%: 2018 +51k, 2019 +96k, 2020 +8k, 2021 +20k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 66 | 90.9% | -6,207 | -21,247 | 0.95 | -31,318 | 0 |

By year (real): 2022 -16,152, 2023 8,472, 2024 9,639, 2025 35,092, 2026 -43,258
Entry variants (real): skip/all -6,207, skip/one 27,216, next/all -37,086, next/one 5,929
Real prices found: 100%.

**Clear: NO.**

## VIX 18-22 (209 development days, 175 final days)

Settings: 142. Passing development: **15**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 172 trades, 94% won, Rs 384,998, worst -26,439; years at -20%: 2018 +140k, 2019 +46k, 2020 +86k, 2021 +113k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 125 | 86.4% | -81,253 | -101,215 | 0.77 | -30,243 | 0 |

By year (real): 2022 -134,677, 2023 0, 2024 17,404, 2025 30,216, 2026 5,804
Entry variants (real): skip/all -81,253, skip/one -75, next/all -168,818, next/one 1,466
Real prices found: 97%.

**Clear: NO.**


## Rounds 23-24 verdict: the leftover days (1 Dec 2026)

- Round 23 (only the 541 leftover days of 2022-26, every direction, every trade shape incl. butterflies and tight
  condors): **nothing**. Ten of eleven groups had too few development days (the leftover days are mostly a low-VIX
  2023-26 effect); "every leftover day" chose a call spread 2.5% / 300 that LOST with real prices (263 trades,
  92.4% won, Rs -21,653, PF 0.89).
- Round 24 (VIX levels with the full history, fixing round 11's dropped 2017): VIX under 11 / 11-12 / under 12 /
  12-13 / under 13: nothing (the best lost with real prices). VIX 13-14 (64 trades, 98.4%, Rs +11,381, luck 45%) and
  VIX 14-16 (93 trades, 100%, Rs +28,359, luck 20%) pass but are subsets of the attached VIX 12-16 card with the
  same trade: evidence only. VIX 16-18 and 18-22 lost.
- **Conclusion:** the leftover 45% of days (mostly low-VIX calm days, mild falls and some bearish days) have no
  trade that meets the rules with end-of-day option prices held to expiry. Coverage stays at 55%. What could still
  change this: managed exits (stop / take-profit, needs intraday option prices), real 2017-21 option prices for a
  fuller development period, and the live paper record.

# Round 25: expiry days (enter on the expiry day, next expiries)

## every expiry day (176 development days, 256 final days)

Settings: 142. Passing development: **0**. Not clear.

## expiry day, bullish (68 development days, 71 final days)

Settings: 142. Passing development: **13**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 67 trades, 96% won, Rs 138,301, worst -22,101; years at -20%: 2019 +27k, 2020 +35k, 2021 +54k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 51 | 80.4% | -134,734 | -146,137 | 0.43 | -30,256 | 0 |

By year (real): 2022 -85,946, 2023 3,926, 2024 -892, 2025 -22,921, 2026 -28,902
Entry variants (real): next/all -134,734, next/one -35,405
Real prices found: 98%.

**Clear: NO.**

## expiry day, mild up (20 development days, 32 final days)

Settings: 142. Passing development: **0**. Not clear.

## expiry day, sideways (18 development days, 32 final days)

Settings: 142. Passing development: **0**. Not clear.

## expiry day, mild down (21 development days, 43 final days)

Settings: 142. Passing development: **0**. Not clear.

## expiry day, bearish (49 development days, 78 final days)

Settings: 142. Passing development: **9**. Chosen: **call buy call 0.0% above, expiry after next** (development 48 trades, 46% won, Rs 172,526, worst -25,710; years at -20%: 2019 +3k, 2020 +70k, 2021 +12k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 75 | 40.0% | 15,647 | 10,770 | 1.02 | -23,107 | 0 |

By year (real): 2022 -4,058, 2023 18,885, 2024 103,392, 2025 233, 2026 -102,806
Entry variants (real): next/all 15,647, next/one 155,082
Real prices found: 100%.

**Clear: NO.**

## expiry day, not bearish (127 development days, 178 final days)

Settings: 142. Passing development: **0**. Not clear.

## expiry day, VIX under 12 (8 development days, 62 final days)

Settings: 142. Passing development: **0**. Not clear.

## expiry day, VIX 12-16 (55 development days, 114 final days)

Settings: 142. Passing development: **0**. Not clear.

## expiry day, VIX 16+ (113 development days, 80 final days)

Settings: 142. Passing development: **4**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 112 trades, 92% won, Rs 143,128, worst -30,000; years at -20%: 2019 +61k, 2020 +24k, 2021 +76k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 73 | 86.3% | -39,782 | -49,268 | 0.84 | -30,719 | 0 |

By year (real): 2022 -72,027, 2023 4,190, 2024 19,296, 2025 22,063, 2026 -13,305
Entry variants (real): next/all -39,782, next/one -21,521
Real prices found: 92%.

**Clear: NO.**

## expiry day, uptrend (104 development days, 134 final days)

Settings: 142. Passing development: **3**. Chosen: **put spread put 3.0% below, 300 pt spread, expiry after next** (development 103 trades, 93% won, Rs 40,789, worst -18,610; years at -20%: 2019 +35k, 2020 +8k, 2021 +9k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 129 | 93.8% | 12,791 | 3,748 | 1.12 | -18,938 | 0 |

By year (real): 2022 -14,124, 2023 -4,607, 2024 12,981, 2025 23,685, 2026 -5,144
Entry variants (real): next/all 12,791, next/one 22,874
Real prices found: 98%.

**Clear: NO.**

## expiry day, not in an uptrend (64 development days, 122 final days)

Settings: 142. Passing development: **0**. Not clear.


## Verdict, round 25 (expiry days), 2 Dec 2026

Nothing attached. 8 of 12 expiry-day situations had no setting pass development at all. The 4 that reached the
real-price check failed it: bullish expiry day lost Rs 1.35 lakh (80% won), bearish expiry day won only 40% (a
bought call), VIX 16+ lost Rs 40k (86% won), uptrend won 93.8% and made Rs 12.8k, but lost in 2022-24 and had
profit factor 1.12 (needs 1.2). Expiry days stay uncovered: entering on the expiry day with the next expiries is
not clear on its own.

# Round 26: leftover days, third expiry

## leftover mild up (25 development days, 116 final days)

Settings: 71. Passing development: **0**. Not clear.

## leftover mild down (26 development days, 120 final days)

Settings: 71. Passing development: **0**. Not clear.

## leftover sideways (26 development days, 100 final days)

Settings: 71. Passing development: **0**. Not clear.

## leftover bearish (74 development days, 132 final days)

Settings: 71. Passing development: **0**. Not clear.

## leftover calm (77 development days, 336 final days)

Settings: 71. Passing development: **0**. Not clear.

## leftover, VIX under 12 (13 development days, 177 final days)

Settings: 71. Passing development: **0**. Not clear.

## leftover, VIX 12-13 (17 development days, 80 final days)

Settings: 71. Passing development: **0**. Not clear.

## leftover, VIX 13-16 (58 development days, 174 final days)

Settings: 71. Passing development: **0**. Not clear.

## leftover, VIX under 13 (30 development days, 257 final days)

Settings: 71. Passing development: **0**. Not clear.

## every leftover day (220 development days, 541 final days)

Settings: 71. Passing development: **0**. Not clear.


# Round 27: expiry days, third expiry

## every expiry day (176 development days, 256 final days)

Settings: 71. Passing development: **0**. Not clear.

## expiry day, bullish (68 development days, 71 final days)

Settings: 71. Passing development: **4**. Chosen: **put spread put 3.0% below, 500 pt spread, third expiry** (development 67 trades, 94% won, Rs 132,687, worst -25,047; years at -20%: 2019 +23k, 2020 +43k, 2021 +43k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 44 | 75.0% | -104,000 | -110,631 | 0.47 | -30,388 | 0 |

By year (real): 2022 -57,372, 2023 2,154, 2024 -28,602, 2025 3,915, 2026 -24,094
Entry variants (real): next/all -104,000, next/one -73,007
Real prices found: 66%.

**Clear: NO.**

## expiry day, mild up (20 development days, 32 final days)

Settings: 71. Passing development: **0**. Not clear.

## expiry day, sideways (18 development days, 32 final days)

Settings: 71. Passing development: **0**. Not clear.

## expiry day, mild down (21 development days, 43 final days)

Settings: 71. Passing development: **0**. Not clear.

## expiry day, bearish (49 development days, 78 final days)

Settings: 71. Passing development: **6**. Chosen: **put spread put 3.0% below, 500 pt spread, third expiry** (development 48 trades, 94% won, Rs 95,452, worst -29,688; years at -20%: 2019 +34k, 2020 +19k, 2021 +26k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 39 | 84.6% | -5,388 | -11,423 | 0.95 | -29,972 | 0 |

By year (real): 2022 4,695, 2023 5,909, 2024 14,395, 2025 7,086, 2026 -37,473
Entry variants (real): next/all -5,388, next/one -2,062
Real prices found: 53%.

**Clear: NO.**

## expiry day, not bearish (127 development days, 178 final days)

Settings: 71. Passing development: **0**. Not clear.

## expiry day, VIX under 12 (8 development days, 62 final days)

Settings: 71. Passing development: **0**. Not clear.

## expiry day, VIX 12-16 (55 development days, 114 final days)

Settings: 71. Passing development: **0**. Not clear.

## expiry day, VIX 16+ (113 development days, 80 final days)

Settings: 71. Passing development: **2**. Chosen: **put spread put 3.0% below, 500 pt spread, third expiry** (development 111 trades, 92% won, Rs 168,630, worst -29,688; years at -20%: 2019 +79k, 2020 +17k, 2021 +68k).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2022-26 | 52 | 80.8% | -99 | -6,856 | 1.00 | -28,398 | 0 |

By year (real): 2022 -14,051, 2023 2,923, 2024 17,120, 2025 17,042, 2026 -23,134
Entry variants (real): next/all -99, next/one -36,090
Real prices found: 67%.

**Clear: NO.**

## expiry day, uptrend (104 development days, 134 final days)

Settings: 71. Passing development: **0**. Not clear.

## expiry day, not in an uptrend (64 development days, 122 final days)

Settings: 71. Passing development: **0**. Not clear.


## Verdict, rounds 26-27 (third expiry), 2 Dec 2026

Nothing attached. Round 26: no setting passed development for any of the 10 leftover situations. Structural reason:
the leftover days are few in 2017-21 (25-77 days per situation, 13 for VIX under 12), because most old days are
covered by an attached card; development needs 30+ trades and 3 profitable years, which so few days cannot give.
Round 27 (expiry day, third expiry): the 3 situations that reached real prices all lost or won under 90%
(bullish 75% won, -Rs 1.04 lakh; bearish 84.6%, -Rs 5k; VIX 16+ 80.8%, -Rs 99). (The labels in round 27 were
first printed as "expiry after next"; corrected to "third expiry", the trades themselves were on the third.)

## Where coverage stands after rounds 23-27 (2 Dec 2026)

Five rounds aimed at the leftover days attached nothing. Day coverage stays 55% (70% of non-expiry days). Under
the owner's rules (90%+ won, both halves, all variants, Rs 31,500 cap, never an unclear strategy), the data does
not support going further with end-of-day entries:
- expiry days (256, 21% of days): entering on them fails in every form tried (next, after next, third expiry);
- leftover non-expiry days (285): mostly VIX under 13; too few days in 2017-21 to develop a rule, and the direct
  real-price tests (rounds 23-24) lost or won under 90%.
What could move it, each an owner decision: real 2017-21 option prices (more development days and no estimates),
intraday option data (managed exits / stop-losses change the win rate), or a different rule set.

## Which rule blocks the leftover / expiry days (diagnostic, 2 Dec 2026; hindsight, NOT used to attach)

`tools/which_rule_blocks.py`: every grid setting (round 23 grid, nearest / after next / third expiry) on every
round 25-26 situation, real prices 2022-26: 4,601 settings with trades. Share failing each rule: both halves 83%,
variants 81%, 90% won 78%, PF 1.2 76%, profit at 2 pts 70%, profit 66%, prices 80% 22%, 30 trades 14%, worst 0%.
87 settings (1.9%) pass EVERY real-price rule, e.g. leftover VIX 13-16, put spread 3% / 500 third expiry (66
trades, 94% won, Rs 77.5k, PF 3.4); expiry day in an uptrend, call spread 3% / 500 after next (59, 95%, Rs 80k).
But they are picked in hindsight out of 4,601 tries, and the development stage (estimated 2017-21 prices) chose
other settings. So the blocking step is the choice of setting, made on estimated old prices. Not attached.

# Round 28a: leftover days, development on real 2022-24 prices

## leftover mild up (79 development days, 37 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover mild down (65 development days, 55 final days)

Settings: 213. Passing development: **3**. Chosen: **call spread call 1.0% above, 400 pt spread, next expiry** (development 2022-24: 38 trades, 97.4% won, Rs 24,883, PF 4.33, worst -7,478).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 34 | 94.1% | 12,610 | 8,546 | 1.84 | -11,803 | 0 |

By year (final): 2025 24 trades Rs 979, 2026 10 trades Rs 11,631
Entry variants (final): skip/all 12,610, skip/one 9,296, next/all 3,981, next/one 25,443
Real prices found: 100%.

Luck check (reported only): 57% of random same-size day sets (2025-26) earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## leftover sideways (64 development days, 36 final days)

Settings: 213. Passing development: **1**. Chosen: **put spread put 2.5% below, 400 pt spread, third expiry** (development 2022-24: 40 trades, 90.0% won, Rs 31,318, PF 2.38, worst -14,435).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 19 | 94.7% | 13,003 | 10,535 | 1.95 | -13,692 | 0 |

By year (final): 2025 14 trades Rs 20,588, 2026 5 trades Rs -7,585
Entry variants (final): skip/all 13,003, skip/one 4,205, next/all 24,748, next/one 9,495
Real prices found: 86%.

**Clear: NO.**

## leftover bearish (76 development days, 56 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover calm (208 development days, 128 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover, VIX under 12 (87 development days, 90 final days)

Settings: 213. Passing development: **5**. Chosen: **put spread put 3.0% below, 400 pt spread, third expiry** (development 2022-24: 46 trades, 97.8% won, Rs 29,710, PF 20.99, worst -1,487).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 40 | 92.5% | 2,361 | -2,837 | 1.09 | -13,825 | 0 |

By year (final): 2025 28 trades Rs 20,262, 2026 12 trades Rs -17,901
Entry variants (final): skip/all 2,361, skip/one -4,510, next/all -132, next/one -13,548
Real prices found: 68%.

**Clear: NO.**

## leftover, VIX 12-13 (48 development days, 32 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover, VIX 13-16 (119 development days, 55 final days)

Settings: 213. Passing development: **13**. Chosen: **call spread call 2.5% above, 500 pt spread, third expiry** (development 2022-24: 52 trades, 90.4% won, Rs 87,968, PF 3.12, worst -29,598).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 21 | 81.0% | -33,568 | -36,297 | 0.62 | -30,110 | 0 |

By year (final): 2025 15 trades Rs -50,662, 2026 6 trades Rs 17,094
Entry variants (final): skip/all -33,568, skip/one 30,644, next/all -103,810, next/one 4,096
Real prices found: 95%.

**Clear: NO.**

## leftover, VIX under 13 (135 development days, 122 final days)

Settings: 213. Passing development: **4**. Chosen: **put spread put 2.5% below, 400 pt spread, third expiry** (development 2022-24: 74 trades, 90.5% won, Rs 39,468, PF 2.06, worst -13,135).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 59 | 86.4% | -21,827 | -29,493 | 0.75 | -25,184 | 0 |

By year (final): 2025 35 trades Rs 41,674, 2026 24 trades Rs -63,501
Entry variants (final): skip/all -21,827, skip/one -2,092, next/all -34,626, next/one -23,485
Real prices found: 75%.

**Clear: NO.**

## every leftover day (329 development days, 212 final days)

Settings: 213. Passing development: **0**. Not clear.


# Round 28b: expiry days, development on real 2022-24 prices

## every expiry day (156 development days, 100 final days)

Settings: 213. Passing development: **3**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 2022-24: 97 trades, 96.9% won, Rs 36,977, PF 2.69, worst -9,735).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 83 | 92.8% | -35,880 | -44,212 | 0.52 | -25,555 | 0 |

By year (final): 2025 40 trades Rs -10,889, 2026 43 trades Rs -24,991
Entry variants (final): next/all -35,880, next/one -3,257
Real prices found: 100%.

**Clear: NO.**

## expiry day, bullish (45 development days, 26 final days)

Settings: 213. Passing development: **0**. Not clear.

## expiry day, mild up (23 development days, 9 final days)

Settings: 213. Passing development: **0**. Not clear.

## expiry day, sideways (18 development days, 14 final days)

Settings: 213. Passing development: **0**. Not clear.

## expiry day, mild down (24 development days, 19 final days)

Settings: 213. Passing development: **0**. Not clear.

## expiry day, bearish (46 development days, 32 final days)

Settings: 213. Passing development: **18**. Chosen: **put spread put 2.5% below, 400 pt spread, expiry after next** (development 2022-24: 42 trades, 92.9% won, Rs 65,102, PF 3.58, worst -22,943).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 29 | 86.2% | -6,007 | -9,775 | 0.88 | -23,958 | 0 |

By year (final): 2025 14 trades Rs 15,207, 2026 15 trades Rs -21,214
Entry variants (final): next/all -6,007, next/one 6,831
Real prices found: 94%.

**Clear: NO.**

## expiry day, not bearish (110 development days, 68 final days)

Settings: 213. Passing development: **0**. Not clear.

## expiry day, VIX under 12 (31 development days, 31 final days)

Settings: 213. Passing development: **0**. Not clear.

## expiry day, VIX 12-16 (70 development days, 44 final days)

Settings: 213. Passing development: **11**. Chosen: **put spread put 3.0% below, 500 pt spread, expiry after next** (development 2022-24: 45 trades, 95.6% won, Rs 38,585, PF 2.46, worst -24,718).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 32 | 84.4% | -45,575 | -49,733 | 0.50 | -29,165 | 0 |

By year (final): 2025 17 trades Rs -8,104, 2026 15 trades Rs -37,471
Entry variants (final): next/all -45,575, next/one -19,899
Real prices found: 100%.

**Clear: NO.**

## expiry day, VIX 16+ (55 development days, 25 final days)

Settings: 213. Passing development: **3**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 2022-24: 54 trades, 96.3% won, Rs 29,148, PF 2.55, worst -9,735).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 24 | 79.2% | -24,199 | -27,317 | 0.51 | -23,585 | 0 |

By year (final): 2025 8 trades Rs -17,326, 2026 16 trades Rs -6,873
Entry variants (final): next/all -24,199, next/one -31,972
Real prices found: 100%.

**Clear: NO.**

## expiry day, uptrend (99 development days, 35 final days)

Settings: 213. Passing development: **5**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 2022-24: 50 trades, 100.0% won, Rs 23,584, PF inf, worst 9).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 25 | 96.0% | 7,256 | 5,085 | 25.10 | -301 | 0 |

By year (final): 2025 22 trades Rs 5,266, 2026 3 trades Rs 1,990
Entry variants (final): next/all 7,256, next/one 4,016
Real prices found: 100%.

Luck check (reported only): 24% of random same-size day sets (2025-26) earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## expiry day, not in an uptrend (57 development days, 65 final days)

Settings: 213. Passing development: **2**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 2022-24: 47 trades, 93.6% won, Rs 13,393, PF 1.61, worst -9,735).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 58 | 91.4% | -43,137 | -49,297 | 0.42 | -25,555 | 0 |

By year (final): 2025 18 trades Rs -16,156, 2026 40 trades Rs -26,981
Entry variants (final): next/all -43,137, next/one -12,480
Real prices found: 100%.

**Clear: NO.**


## Verdict, round 28 (development on REAL 2022-24 prices), 2 Dec 2026

Two clear, attached as cards (status "tested", not approved):
- 28a leftover mild down: call spread 1% / 400, nearest expiry, only when no other situation gives a trade.
  Development 2022-24: 38 trades, 97% won, Rs +24,883. Final 2025-26: 34 trades, 94.1% won, Rs +12,610 (2 pts
  +8,546), PF 1.84, worst -11,803; all 4 variants profitable. Luck check 57% (weak).
- 28b expiry day, uptrend: call spread 3% / 400 entered ON the expiry day, next expiry. Development: 50 trades,
  100% won, Rs +23,584. Final: 25 trades, 96.0% won, Rs +7,256 (2 pts +5,085), PF 25.1, worst -301; both
  variants profitable. Luck check 24%.
Not clear: 7 other situations chosen on 2022-24 failed 2025-26 (e.g. every expiry day: 92.8% won but Rs -35,880),
which shows the final test does its job. Coverage (`tools/situation_frequency.py`): 55% -> **67%** of days.

# Round 29a: leftover days (after 19 situations), real-price development

## leftover mild up (56 development days, 28 final days)

Settings: 213. Passing development: **7**. Chosen: **put spread put 1.5% below, 400 pt spread, next expiry** (development 2022-24: 36 trades, 100.0% won, Rs 23,263, PF inf, worst 18).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 22 | 90.9% | -140 | -2,740 | 0.98 | -4,107 | 0 |

By year (final): 2025 13 trades Rs 3,274, 2026 9 trades Rs -3,414
Entry variants (final): skip/all -140, skip/one -309, next/all -140, next/one -309
Real prices found: 100%.

**Clear: NO.**

## leftover sideways (46 development days, 22 final days)

Settings: 213. Passing development: **1**. Chosen: **put spread put 2.5% below, 400 pt spread, third expiry** (development 2022-24: 40 trades, 90.0% won, Rs 31,318, PF 2.38, worst -14,435).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 19 | 94.7% | 13,003 | 10,535 | 1.95 | -13,692 | 0 |

By year (final): 2025 14 trades Rs 20,588, 2026 5 trades Rs -7,585
Entry variants (final): skip/all 13,003, skip/one 4,205, next/all 13,003, next/one 4,205
Real prices found: 86%.

**Clear: NO.**

## leftover bearish (30 development days, 24 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover mild up, VIX under 13 (36 development days, 20 final days)

Settings: 213. Passing development: **4**. Chosen: **put spread put 3.0% below, 400 pt spread, third expiry** (development 2022-24: 30 trades, 93.3% won, Rs 11,234, PF 2.19, worst -7,027).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 15 | 93.3% | 11,240 | 9,291 | 14.22 | -850 | 0 |

By year (final): 2025 8 trades Rs 5,837, 2026 7 trades Rs 5,402
Entry variants (final): skip/all 11,240, skip/one 5,265, next/all 11,240, next/one 5,265
Real prices found: 75%.

**Clear: NO.**

## leftover sideways, VIX under 13 (26 development days, 18 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover mild up, uptrend (47 development days, 11 final days)

Settings: 213. Passing development: **6**. Chosen: **put spread put 1.0% below, 400 pt spread, next expiry** (development 2022-24: 42 trades, 97.6% won, Rs 24,370, PF 13.20, worst -1,997).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 10 | 100.0% | 5,808 | 4,578 | inf | 60 | 0 |

By year (final): 2025 10 trades Rs 5,808, 2026 0 trades Rs 0
Entry variants (final): skip/all 5,808, skip/one 5,430, next/all 5,808, next/one 5,430
Real prices found: 100%.

**Clear: NO.**

## leftover sideways, uptrend (34 development days, 11 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover bearish, uptrend (18 development days, 5 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover bearish, not in an uptrend (12 development days, 19 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover narrow range (under 0.8%) (89 development days, 49 final days)

Settings: 213. Passing development: **3**. Chosen: **iron condor put 1.5% below call 2.5% above, 300 pt spread, next expiry** (development 2022-24: 31 trades, 100.0% won, Rs 7,209, PF inf, worst 4).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 25 | 96.0% | 5,340 | 3,370 | 3.60 | -2,057 | 0 |

By year (final): 2025 14 trades Rs 2,521, 2026 11 trades Rs 2,819
Entry variants (final): skip/all 5,340, skip/one 4,854, next/all 5,340, next/one 4,854
Real prices found: 100%.

Luck check (reported only): 57% of random same-size day sets (2025-26) earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## leftover wide range (0.8%+) (46 development days, 29 final days)

Settings: 213. Passing development: **2**. Chosen: **call spread call 2.0% above, 300 pt spread, expiry after next** (development 2022-24: 46 trades, 93.5% won, Rs 32,524, PF 2.21, worst -13,877).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 24 | 87.5% | 14,940 | 11,822 | 1.47 | -16,721 | 0 |

By year (final): 2025 11 trades Rs 2,371, 2026 13 trades Rs 12,569
Entry variants (final): skip/all 14,940, skip/one 17,640, next/all 14,940, next/one 17,640
Real prices found: 100%.

**Clear: NO.**

## leftover, midcap lags (27 development days, 20 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover, VIX up 10%+ over 5 days (12 development days, 6 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover Friday (10 development days, 19 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover, 2 trading days to expiry (42 development days, 27 final days)

Settings: 213. Passing development: **2**. Chosen: **put spread put 2.0% below, 500 pt spread, third expiry** (development 2022-24: 34 trades, 91.2% won, Rs 19,729, PF 1.39, worst -26,859).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 20 | 85.0% | -1,185 | -3,783 | 0.98 | -31,106 | 0 |

By year (final): 2025 10 trades Rs 25,234, 2026 10 trades Rs -26,418
Entry variants (final): skip/all -1,185, skip/one 234, next/all -1,185, next/one 234
Real prices found: 83%.

**Clear: NO.**

## leftover, 1 trading day to expiry (59 development days, 29 final days)

Settings: 213. Passing development: **7**. Chosen: **call spread call 2.0% above, 400 pt spread, expiry after next** (development 2022-24: 58 trades, 93.1% won, Rs 20,981, PF 1.65, worst -18,857).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 28 | 89.3% | -3,408 | -7,047 | 0.90 | -22,024 | 0 |

By year (final): 2025 16 trades Rs 7,203, 2026 12 trades Rs -10,611
Entry variants (final): skip/all -3,408, skip/one -12,025, next/all -3,408, next/one -12,025
Real prices found: 100%.

**Clear: NO.**


# Round 29b: leftover expiry days, real-price development

## leftover expiry day (106 development days, 75 final days)

Settings: 213. Passing development: **2**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 2022-24: 47 trades, 93.6% won, Rs 13,393, PF 1.61, worst -9,735).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 58 | 91.4% | -43,137 | -49,297 | 0.42 | -25,555 | 0 |

By year (final): 2025 18 trades Rs -16,156, 2026 40 trades Rs -26,981
Entry variants (final): next/all -43,137, next/one -12,480
Real prices found: 100%.

**Clear: NO.**

## leftover expiry day, VIX under 13 (39 development days, 30 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover expiry day, within +-0.39% (48 development days, 31 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover expiry day, bearish (27 development days, 23 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover expiry day, bullish (31 development days, 21 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover expiry day, pullback (above 200, below 50) (33 development days, 11 final days)

Settings: 213. Passing development: **2**. Chosen: **call spread call 3.0% above, 200 pt spread, expiry after next** (development 2022-24: 30 trades, 93.3% won, Rs 20,920, PF 2.92, worst -10,151).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 7 | 100.0% | 4,980 | 4,071 | inf | 351 | 0 |

By year (final): 2025 3 trades Rs 1,385, 2026 4 trades Rs 3,595
Entry variants (final): next/all 4,980, next/one 1,769
Real prices found: 64%.

**Clear: NO.**

## leftover expiry day, below the 200-day average (24 development days, 54 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover expiry day, many at the high (16 development days, 16 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover expiry day, many at the low (17 development days, 16 final days)

Settings: 213. Passing development: **0**. Not clear.

## leftover expiry day, VIX 5-day fall 5%+ (36 development days, 19 final days)

Settings: 213. Passing development: **0**. Not clear.


## Verdict, round 29 (more leftover / expiry-day situations, real-price development), 2 Dec 2026

One clear, attached as TWO linked half-cards (both or none): leftover narrow range (under 0.8%) -> iron condor put
1.5% below + call 2.5% above, 300 wings, nearest expiry. Development 2022-24: 31 trades, 100% won, Rs +7,209.
Final 2025-26: 25 trades, 96.0% won, Rs +5,340 (2 pts +3,370), PF 3.60, worst -2,057. Luck check 57% (weak).
Near misses that failed only on too few final trades / prices (not attached): leftover sideways (19 trades, 94.7%),
mild up with VIX under 13 (15, 93.3%, prices 75%), mild up in an uptrend (10, 100%), expiry-day pullback (7).
Coverage: 67% -> **72%** of days (872 of 1,210); 95.8% won; 6.4 trades a week.

# Round 30a: last leftover normal days, day shape, wider grid

## leftover normal day (104 development days, 53 final days)

Settings: 303. Passing development: **1**. Chosen: **put spread put 2.5% below, 500 pt spread, third expiry** (development 2022-24: 69 trades, 91.3% won, Rs 44,354, PF 1.55, worst -24,013).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 30 | 96.7% | 58,926 | 52,260 | 193.22 | -307 | 0 |

By year (final): 2025 16 trades Rs 26,760, 2026 14 trades Rs 32,166
Entry variants (final): skip/all 58,926, skip/one 32,979, next/all 58,926, next/one 32,979
Real prices found: 73%.

**Clear: NO.**

## leftover normal day, within +-0.39% (77 development days, 33 final days)

Settings: 303. Passing development: **2**. Chosen: **put spread put 4.5% below, 400 pt spread, third expiry** (development 2022-24: 60 trades, 100.0% won, Rs 18,170, PF inf, worst 15).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 26 | 100.0% | 7,266 | 4,514 | inf | 8 | 0 |

By year (final): 2025 18 trades Rs 5,095, 2026 8 trades Rs 2,171
Entry variants (final): skip/all 7,266, skip/one 4,229, next/all 7,266, next/one 4,229
Real prices found: 84%.

Luck check (reported only): 63% of random same-size day sets (2025-26) earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## leftover normal day, bearish (27 development days, 18 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover normal day, VIX under 13 (56 development days, 32 final days)

Settings: 303. Passing development: **2**. Chosen: **put spread put 4.0% below, 400 pt spread, third expiry** (development 2022-24: 47 trades, 100.0% won, Rs 13,887, PF inf, worst 57).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 26 | 100.0% | 8,441 | 5,138 | inf | 66 | 0 |

By year (final): 2025 15 trades Rs 4,642, 2026 11 trades Rs 3,799
Entry variants (final): skip/all 8,441, skip/one 4,490, next/all 8,441, next/one 4,490
Real prices found: 81%.

Luck check (reported only): 45% of random same-size day sets (2025-26) earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## leftover normal day, VIX 13+ (48 development days, 21 final days)

Settings: 303. Passing development: **3**. Chosen: **call spread call 3.0% above, 200 pt spread, third expiry** (development 2022-24: 42 trades, 97.6% won, Rs 37,395, PF 4.16, worst -11,835).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 15 | 93.3% | 14,143 | 12,194 | 2.19 | -11,890 | 0 |

By year (final): 2025 6 trades Rs -5,694, 2026 9 trades Rs 19,837
Entry variants (final): skip/all 14,143, skip/one 2,904, next/all 14,143, next/one 2,904
Real prices found: 94%.

**Clear: NO.**

## leftover normal day, yesterday up (61 development days, 29 final days)

Settings: 303. Passing development: **10**. Chosen: **put spread put 2.5% below, 500 pt spread, third expiry** (development 2022-24: 42 trades, 92.9% won, Rs 32,996, PF 1.78, worst -21,070).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 13 | 92.3% | 22,111 | 19,453 | 73.13 | -307 | 0 |

By year (final): 2025 6 trades Rs 7,848, 2026 7 trades Rs 14,263
Entry variants (final): skip/all 22,111, skip/one 16,272, next/all 22,111, next/one 16,272
Real prices found: 68%.

**Clear: NO.**

## leftover normal day, yesterday down (43 development days, 24 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover normal day, upper half of the range (50 development days, 26 final days)

Settings: 303. Passing development: **1**. Chosen: **put spread put 4.0% below, 400 pt spread, third expiry** (development 2022-24: 40 trades, 100.0% won, Rs 18,653, PF inf, worst 57).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 20 | 95.0% | -6,755 | -9,354 | 0.62 | -17,618 | 0 |

By year (final): 2025 12 trades Rs 5,763, 2026 8 trades Rs -12,518
Entry variants (final): skip/all -6,755, skip/one -9,191, next/all -6,755, next/one -9,191
Real prices found: 91%.

**Clear: NO.**

## leftover normal day, lower half of the range (54 development days, 27 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover normal day, gap up (18 development days, 9 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover normal day, gap down (12 development days, 12 final days)

Settings: 303. Passing development: **0**. Not clear.


# Round 30b: last leftover expiry days, day shape, wider grid

## leftover expiry day (106 development days, 75 final days)

Settings: 303. Passing development: **2**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 2022-24: 47 trades, 93.6% won, Rs 13,393, PF 1.61, worst -9,735).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 58 | 91.4% | -43,137 | -49,297 | 0.42 | -25,555 | 0 |

By year (final): 2025 18 trades Rs -16,156, 2026 40 trades Rs -26,981
Entry variants (final): next/all -43,137, next/one -12,480
Real prices found: 100%.

**Clear: NO.**

## leftover expiry day, bullish (31 development days, 21 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover expiry day, bearish (27 development days, 23 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover expiry day, within +-0.39% (48 development days, 31 final days)

Settings: 303. Passing development: **3**. Chosen: **put spread put 5.0% below, 300 pt spread, expiry after next** (development 2022-24: 32 trades, 100.0% won, Rs 9,596, PF inf, worst 2).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 18 | 100.0% | 3,657 | 1,995 | inf | 2 | 0 |

By year (final): 2025 9 trades Rs 980, 2026 9 trades Rs 2,677
Entry variants (final): next/all 3,657, next/one 2,439
Real prices found: 72%.

**Clear: NO.**

## leftover expiry day, VIX under 13 (39 development days, 30 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover expiry day, VIX 13-20 (48 development days, 39 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover expiry day, VIX 20+ (19 development days, 6 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover expiry day, yesterday up (51 development days, 40 final days)

Settings: 303. Passing development: **3**. Chosen: **put spread put 4.5% below, 400 pt spread, expiry after next** (development 2022-24: 42 trades, 97.6% won, Rs 19,713, PF 8.61, worst -2,592).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 33 | 97.0% | 14,366 | 10,498 | 3.17 | -6,634 | 0 |

By year (final): 2025 11 trades Rs 6,349, 2026 22 trades Rs 8,017
Entry variants (final): next/all 14,366, next/one 1,481
Real prices found: 85%.

Luck check (reported only): 21% of random same-size day sets (2025-26) earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## leftover expiry day, yesterday down (55 development days, 35 final days)

Settings: 303. Passing development: **4**. Chosen: **call spread call 3.0% above, 400 pt spread, next expiry** (development 2022-24: 32 trades, 96.9% won, Rs 17,735, PF 2.82, worst -9,735).

| Setting | Period | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Profit factor | Worst | No real price |
|---|---|---|---|---|---|---|---|---|
| final, REAL prices | 2025-26 | 24 | 91.7% | 12,365 | 9,656 | 6.53 | -1,771 | 0 |

By year (final): 2025 7 trades Rs 2,298, 2026 17 trades Rs 10,067
Entry variants (final): next/all 12,365, next/one 10,277
Real prices found: 100%.

Luck check (reported only): 18% of random same-size day sets (2025-26) earned as much.
A trade no attached card uses.

**Clear: YES - attach.**

## leftover expiry day, upper half of the range (49 development days, 36 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover expiry day, lower half of the range (57 development days, 39 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover expiry day, gap up (36 development days, 16 final days)

Settings: 303. Passing development: **0**. Not clear.

## leftover expiry day, gap down (15 development days, 13 final days)

Settings: 303. Passing development: **0**. Not clear.


## Verdict, round 30 (last leftover days, day shape, wider grid), 2 Dec 2026

Four clear, attached (status "tested", not approved), each only when no other situation gives a trade:
- leftover calm normal day (+-0.39%): put spread 4.5% / 400, THIRD expiry. Final 2025-26: 26 trades, 100% won,
  Rs +7,266 (2 pts +4,514), worst +8; prices found 84%. Luck check 63% (weak).
- leftover normal day, VIX under 13: put spread 4% / 400, THIRD expiry. Final: 26 trades, 100% won, Rs +8,441.
  Luck 45% (weak). Effective days: those the calm card leaves.
- leftover expiry day after an UP day: put spread 4.5% / 400 entered on the expiry day, expiry after next. Final:
  33 trades, 97.0% won, Rs +14,366, PF 3.17, worst -6,634. Luck 21%.
- leftover expiry day after a DOWN day: call spread 3% / 400 entered on the expiry day, next expiry (same trade as
  the expiry-day uptrend card). Final: 24 trades, 91.7% won, Rs +12,365, PF 6.53, worst -1,771. Luck 18%.
Code: third-expiry cards ("third_weekly"), the "yesterday's move" fact, the menu asks the third expiry and skips
legs of cards that cannot fit given today's expiry status.

## COVERAGE TARGET REACHED (2 Dec 2026): 92% of days

`tools/situation_frequency.py`, real prices 2022 - Nov 2026, 25 attached cards (24 situations; the iron condor is
two half-cards): trade on **1,110 of 1,210 days (92%)**; bullish 97%, bearish 87%, sideways 90%, other 91%;
1,868 trades, 7.3 a week, **96.0% won**, net Rs 13.1 lakh; 1 week of 256 with no trade.
Read with care:
- the 8 cards from rounds 28-30 were chosen on real 2022-24 prices and passed ONE final test on 2025 - Nov 2026,
  with 24-34 final trades each: thinner evidence than the older cards (100+ real trades);
- rounds 28-30 tried 72 situations x up to 303 settings; the final test guards against that, but luck checks of
  45-63% (leftover mild down, condor, calm, low VIX) mean those edges are not clearly better than random days;
- the 92% includes the development years of the new cards (2022-24), so it is partly in-sample;
- live paper trading is the real test: watch the 8 new cards first.
