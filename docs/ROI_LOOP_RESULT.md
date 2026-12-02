# ROI loop (REAL prices; choice on 2022-24, test once on 2025 - Nov 2026)

Made by `tools/roi_loop.py` (plan: docs/CLIMATE_TEST_PLAN.md, ROI loop). 1 lot per trade, spreads only,
capital = wing x 65 per open trade. ROI a month = average monthly profit / fixed capital.

Order (2022-24 return on capital per day open): D 24.2%/month, F 8.3%/month, A 6.9%/month, E 5.8%/month, B 5.5%/month, I 2.7%/month, G 1.6%/month, H 1.4%/month, C 1.2%/month

## Development 2022-24 (every setting)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| capital Rs 100,000, take profit none | 299 | 95.7% | 105,282 | **2.92%** | -26.2% | 16.5% | yes | no |
| capital Rs 150,000, take profit none | 459 | 96.1% | 198,336 | **3.67%** | -19.3% | 22.8% | yes | yes |
| capital Rs 200,000, take profit none | 550 | 96.0% | 222,904 | **3.10%** | -25.0% | 18.8% | yes | no |
| capital Rs 300,000, take profit none | 707 | 96.6% | 373,789 | **3.46%** | -21.7% | 7.2% | yes | no |
| capital Rs 442,000, take profit none | 754 | 96.6% | 408,257 | **2.57%** | -14.6% | 4.5% | yes | yes |
| capital Rs 100,000, take profit 50% | 394 | 97.0% | 116,123 | **3.23%** | -27.2% | 18.4% | yes | no |
| capital Rs 150,000, take profit 50% | 579 | 97.2% | 169,373 | **3.14%** | -35.1% | 9.7% | yes | no |
| capital Rs 200,000, take profit 50% | 670 | 97.2% | 232,372 | **3.23%** | -24.2% | 5.0% | yes | no |
| capital Rs 300,000, take profit 50% | 752 | 96.9% | 260,240 | **2.41%** | -21.8% | 3.8% | yes | no |
| capital Rs 442,000, take profit 50% | 754 | 96.9% | 265,474 | **1.67%** | -14.8% | 2.9% | yes | yes |
| capital Rs 100,000, take profit 65% | 366 | 96.4% | 108,747 | **3.02%** | -25.8% | 19.3% | yes | no |
| capital Rs 150,000, take profit 65% | 549 | 97.1% | 176,478 | **3.27%** | -34.1% | 34.4% | yes | no |
| capital Rs 200,000, take profit 65% | 647 | 96.8% | 237,692 | **3.30%** | -25.1% | 16.8% | yes | no |
| capital Rs 300,000, take profit 65% | 751 | 96.7% | 293,422 | **2.72%** | -22.3% | 9.9% | yes | no |
| capital Rs 442,000, take profit 65% | 754 | 96.7% | 302,319 | **1.90%** | -15.1% | 6.1% | yes | yes |
| capital Rs 100,000, take profit 80% | 332 | 97.0% | 168,874 | **4.69%** | -21.3% | 11.5% | yes | no |
| capital Rs 150,000, take profit 80% | 513 | 96.5% | 183,158 | **3.39%** | -33.3% | 31.4% | yes | no |
| capital Rs 200,000, take profit 80% | 610 | 96.4% | 245,863 | **3.41%** | -24.5% | 18.8% | yes | no |
| capital Rs 300,000, take profit 80% | 744 | 96.5% | 335,240 | **3.10%** | -22.0% | 8.6% | yes | no |
| capital Rs 442,000, take profit 80% | 754 | 96.6% | 349,260 | **2.19%** | -14.9% | 5.3% | yes | yes |

## Final test 2025 - Nov 2026 (ONCE, the chosen settings only)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| R1 (no early profit): capital Rs 150,000, take none | 309 | 96.8% | 168,123 | **4.87%** | -24.7% | 14.6% | yes | no |
| R2 (best of all): capital Rs 150,000, take none | 309 | 96.8% | 168,123 | **4.87%** | -24.7% | 14.6% | yes | no |

# ROI loop R3: stop at the close, trade set, smaller capital

Best 5 (2022-24 return on capital while open): A, B, D, E, F

## Development 2022-24 (every setting)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| all spreads, stop none, take none, capital Rs 50,000 | 117 | 94.9% | 38,285 | **2.13%** | -42.9% | 31.8% | NO | no |
| all spreads, stop none, take none, capital Rs 75,000 | 206 | 95.1% | 89,142 | **3.30%** | -34.2% | 22.4% | NO | no |
| all spreads, stop none, take none, capital Rs 100,000 | 299 | 95.7% | 105,282 | **2.92%** | -26.2% | 16.5% | yes | no |
| all spreads, stop none, take none, capital Rs 150,000 | 459 | 96.1% | 198,336 | **3.67%** | -19.3% | 22.8% | yes | yes |
| all spreads, stop none, take none, capital Rs 200,000 | 550 | 96.0% | 222,904 | **3.10%** | -25.0% | 18.8% | yes | no |
| all spreads, stop none, take 80%, capital Rs 50,000 | 132 | 96.2% | 41,837 | **2.32%** | -49.6% | 23.8% | NO | no |
| all spreads, stop none, take 80%, capital Rs 75,000 | 231 | 96.1% | 100,145 | **3.71%** | -30.6% | 12.1% | NO | no |
| all spreads, stop none, take 80%, capital Rs 100,000 | 332 | 97.0% | 168,874 | **4.69%** | -21.3% | 11.5% | yes | no |
| all spreads, stop none, take 80%, capital Rs 150,000 | 513 | 96.5% | 183,158 | **3.39%** | -33.3% | 31.4% | yes | no |
| all spreads, stop none, take 80%, capital Rs 200,000 | 610 | 96.4% | 245,863 | **3.41%** | -24.5% | 18.8% | yes | no |
| all spreads, stop 2x credit, take none, capital Rs 50,000 | 140 | 60.7% | -26,348 | **-1.46%** | -63.4% | 86.0% | NO | no |
| all spreads, stop 2x credit, take none, capital Rs 75,000 | 246 | 65.0% | 2,177 | **0.08%** | -65.3% | 72.9% | NO | no |
| all spreads, stop 2x credit, take none, capital Rs 100,000 | 356 | 65.2% | -11,532 | **-0.32%** | -55.5% | 61.5% | NO | no |
| all spreads, stop 2x credit, take none, capital Rs 150,000 | 527 | 66.0% | 39,944 | **0.74%** | -45.9% | 48.3% | NO | no |
| all spreads, stop 2x credit, take none, capital Rs 200,000 | 600 | 66.8% | 37,893 | **0.53%** | -37.2% | 40.3% | NO | no |
| all spreads, stop 2x credit, take 80%, capital Rs 50,000 | 154 | 63.0% | 406 | **0.02%** | -68.3% | 72.3% | NO | no |
| all spreads, stop 2x credit, take 80%, capital Rs 75,000 | 281 | 65.8% | 10,631 | **0.39%** | -57.4% | 64.1% | NO | no |
| all spreads, stop 2x credit, take 80%, capital Rs 100,000 | 399 | 66.2% | -10,405 | **-0.29%** | -57.1% | 64.7% | NO | no |
| all spreads, stop 2x credit, take 80%, capital Rs 150,000 | 589 | 67.4% | 23,829 | **0.44%** | -47.8% | 51.9% | NO | no |
| all spreads, stop 2x credit, take 80%, capital Rs 200,000 | 659 | 68.3% | 13,633 | **0.19%** | -45.0% | 48.4% | NO | no |
| all spreads, stop 3x credit, take none, capital Rs 50,000 | 134 | 67.2% | 15,578 | **0.87%** | -64.7% | 62.5% | NO | no |
| all spreads, stop 3x credit, take none, capital Rs 75,000 | 236 | 69.9% | 33,101 | **1.23%** | -52.0% | 52.7% | NO | no |
| all spreads, stop 3x credit, take none, capital Rs 100,000 | 336 | 71.7% | 52,514 | **1.46%** | -44.6% | 47.5% | NO | no |
| all spreads, stop 3x credit, take none, capital Rs 150,000 | 504 | 73.6% | 120,471 | **2.23%** | -42.0% | 42.9% | NO | no |
| all spreads, stop 3x credit, take none, capital Rs 200,000 | 583 | 73.9% | 123,533 | **1.72%** | -33.8% | 38.2% | NO | no |
| all spreads, stop 3x credit, take 80%, capital Rs 50,000 | 148 | 73.0% | 34,720 | **1.93%** | -27.3% | 28.8% | NO | no |
| all spreads, stop 3x credit, take 80%, capital Rs 75,000 | 267 | 73.0% | 62,876 | **2.33%** | -29.6% | 29.9% | NO | no |
| all spreads, stop 3x credit, take 80%, capital Rs 100,000 | 375 | 73.3% | 64,113 | **1.78%** | -53.9% | 56.7% | NO | no |
| all spreads, stop 3x credit, take 80%, capital Rs 150,000 | 568 | 75.0% | 114,694 | **2.12%** | -45.7% | 47.9% | NO | no |
| all spreads, stop 3x credit, take 80%, capital Rs 200,000 | 644 | 74.8% | 117,156 | **1.63%** | -37.2% | 41.8% | NO | no |
| best 5, stop none, take none, capital Rs 50,000 | 117 | 96.6% | 56,006 | **3.11%** | -42.9% | 31.8% | yes | no |
| best 5, stop none, take none, capital Rs 75,000 | 201 | 96.0% | 106,067 | **3.93%** | -34.2% | 22.4% | yes | no |
| best 5, stop none, take none, capital Rs 100,000 | 283 | 96.1% | 121,340 | **3.37%** | -26.2% | 15.8% | yes | no |
| best 5, stop none, take none, capital Rs 150,000 | 404 | 96.5% | 201,893 | **3.74%** | -19.3% | 22.8% | yes | yes |
| best 5, stop none, take none, capital Rs 200,000 | 458 | 96.3% | 225,358 | **3.13%** | -25.0% | 18.8% | yes | no |
| best 5, stop none, take 80%, capital Rs 50,000 | 138 | 97.8% | 68,867 | **3.83%** | -49.6% | 6.1% | yes | no |
| best 5, stop none, take 80%, capital Rs 75,000 | 230 | 97.0% | 120,777 | **4.47%** | -30.6% | 4.7% | yes | no |
| best 5, stop none, take 80%, capital Rs 100,000 | 317 | 97.2% | 179,655 | **4.99%** | -21.3% | 11.5% | yes | no |
| best 5, stop none, take 80%, capital Rs 150,000 | 442 | 96.4% | 158,762 | **2.94%** | -46.2% | 41.4% | yes | no |
| best 5, stop none, take 80%, capital Rs 200,000 | 503 | 96.4% | 222,096 | **3.08%** | -34.1% | 20.0% | yes | no |
| best 5, stop 2x credit, take none, capital Rs 50,000 | 137 | 58.4% | -33,074 | **-1.84%** | -63.4% | 86.0% | NO | no |
| best 5, stop 2x credit, take none, capital Rs 75,000 | 226 | 65.0% | -20,754 | **-0.77%** | -62.7% | 70.0% | NO | no |
| best 5, stop 2x credit, take none, capital Rs 100,000 | 312 | 65.7% | -9,709 | **-0.27%** | -54.2% | 60.1% | NO | no |
| best 5, stop 2x credit, take none, capital Rs 150,000 | 431 | 69.6% | 29,325 | **0.54%** | -46.3% | 48.8% | NO | no |
| best 5, stop 2x credit, take none, capital Rs 200,000 | 484 | 70.9% | 56,423 | **0.78%** | -38.2% | 41.4% | yes | no |
| best 5, stop 2x credit, take 80%, capital Rs 50,000 | 156 | 60.9% | -585 | **-0.03%** | -68.3% | 72.3% | NO | no |
| best 5, stop 2x credit, take 80%, capital Rs 75,000 | 257 | 65.8% | -17,642 | **-0.65%** | -57.4% | 64.1% | NO | no |
| best 5, stop 2x credit, take 80%, capital Rs 100,000 | 347 | 66.9% | -30,720 | **-0.85%** | -55.3% | 62.6% | NO | no |
| best 5, stop 2x credit, take 80%, capital Rs 150,000 | 478 | 71.3% | 8,693 | **0.16%** | -47.9% | 53.1% | NO | no |
| best 5, stop 2x credit, take 80%, capital Rs 200,000 | 532 | 72.2% | 29,975 | **0.42%** | -46.0% | 49.7% | NO | no |
| best 5, stop 3x credit, take none, capital Rs 50,000 | 132 | 63.6% | 16,094 | **0.89%** | -64.7% | 62.5% | NO | no |
| best 5, stop 3x credit, take none, capital Rs 75,000 | 220 | 70.0% | 22,591 | **0.84%** | -52.0% | 52.7% | NO | no |
| best 5, stop 3x credit, take none, capital Rs 100,000 | 302 | 72.8% | 66,286 | **1.84%** | -44.6% | 47.5% | yes | no |
| best 5, stop 3x credit, take none, capital Rs 150,000 | 420 | 76.4% | 131,373 | **2.43%** | -42.0% | 42.9% | yes | no |
| best 5, stop 3x credit, take none, capital Rs 200,000 | 471 | 77.3% | 147,739 | **2.05%** | -34.2% | 38.6% | yes | no |
| best 5, stop 3x credit, take 80%, capital Rs 50,000 | 154 | 66.9% | 24,433 | **1.36%** | -36.1% | 28.8% | NO | no |
| best 5, stop 3x credit, take 80%, capital Rs 75,000 | 249 | 71.5% | 46,144 | **1.71%** | -29.6% | 29.9% | NO | no |
| best 5, stop 3x credit, take 80%, capital Rs 100,000 | 334 | 73.7% | 50,154 | **1.39%** | -53.9% | 56.7% | yes | no |
| best 5, stop 3x credit, take 80%, capital Rs 150,000 | 466 | 77.5% | 103,508 | **1.92%** | -46.1% | 54.0% | yes | no |
| best 5, stop 3x credit, take 80%, capital Rs 200,000 | 520 | 78.3% | 149,848 | **2.08%** | -37.3% | 41.9% | yes | no |

## Final test 2025 - Nov 2026 (ONCE, the chosen setting)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| R3: best 5, stop none, take none, capital Rs 150,000 | 284 | 96.5% | 150,283 | **4.36%** | -27.6% | 16.9% | yes | no |

## Verdict, ROI loop R1-R3 (2 Dec 2026)

Highest ROI of ANY of the 80 settings tried, acceptable or not, in 2022-24: **4.99% a month** (best 5 trades,
take profit 80%, capital Rs 1 lakh; worst month -21.3%). Chosen acceptable setting (capital Rs 1.5 lakh, best 5,
held to expiry): 3.74% a month in 2022-24; **4.36% a month in 2025 - Nov 2026** (96.5% won, drawdown 16.9%), but a
-27.6% month, so it fails the pre-set -20% month limit. Stops at the close made every setting worse (they sell at
the worst prices of a bad day); early profit-taking helps a little only at small capital.
Honest ceiling with these trades, 1 lot per trade and loss capped at Rs 31,500: about 4-5% a month, with
months of -20% to -28%. 10% a month is not reachable without breaking the rules (several lots per trade =
losses above Rs 31,500, or naked selling), which would raise the bad months in proportion.

# ROI loop R4: narrower wings, VIX filter, same-expiry limit

## Wing per trade (development 2022-24, same days and sold strikes)

| Trade | Wing | Trades | Won | Net Rs (1 pt) | Net Rs (2 pts) | Credit / capital | ROC a month while open |
|---|---|---|---|---|---|---|---|
| A | 200 | 204 | 92.6% | 87,919 | 34,879 | 8.76% | 9.6% |
| A | 300 | 204 | 92.6% | 142,105 | 89,065 | 8.17% | 10.4% |
| A | 500 | 204 | 93.6% | 224,978 | 171,938 | 6.88% | 9.9% |
| B | 200 | 181 | 98.9% | 45,183 | -1,877 | 2.61% | 14.1% |
| B | 300 | 212 | 99.1% | 64,829 | 9,709 | 2.12% | 11.6% |
| B | 400 | 237 | 98.3% | 65,866 | 4,246 | 1.75% | 7.9% |
| C | 200 | 46 | 87.0% | -8,114 | -20,074 | 5.20% | -4.0% |
| C | 300 | 44 | 86.4% | -923 | -12,363 | 4.82% | -0.3% |
| C | 400 | 47 | 87.2% | 6,953 | -5,267 | 4.03% | 1.7% |
| D | 200 | 37 | 97.3% | 18,056 | 8,436 | 5.66% | 50.8% |
| D | 300 | 37 | 97.3% | 22,657 | 13,037 | 4.41% | 42.5% |
| D | 400 | 38 | 97.4% | 24,883 | 15,003 | 3.44% | 34.6% |
| E | 200 | 76 | 98.7% | 23,821 | 4,061 | 3.43% | 10.3% |
| E | 300 | 79 | 98.7% | 34,479 | 13,939 | 2.89% | 9.6% |
| E | 400 | 82 | 98.8% | 41,319 | 19,999 | 2.41% | 8.3% |
| F | 200 | 26 | 100.0% | 4,751 | -2,009 | 1.41% | 13.1% |
| F | 300 | 31 | 100.0% | 7,209 | -851 | 1.19% | 11.8% |
| G | 200 | 49 | 100.0% | 7,784 | -4,956 | 1.22% | 2.3% |
| G | 300 | 52 | 100.0% | 11,871 | -1,649 | 1.17% | 2.3% |
| G | 400 | 60 | 100.0% | 18,170 | 2,570 | 1.16% | 2.2% |
| H | 200 | 11 | 100.0% | 1,736 | -1,124 | 1.21% | 2.3% |
| H | 300 | 11 | 100.0% | 2,701 | -159 | 1.26% | 2.4% |
| H | 400 | 13 | 100.0% | 3,490 | 110 | 1.03% | 2.0% |
| I | 200 | 32 | 96.9% | 8,175 | -145 | 2.63% | 4.2% |
| I | 300 | 38 | 97.4% | 14,869 | 4,989 | 2.38% | 4.3% |
| I | 400 | 42 | 97.6% | 19,713 | 8,793 | 2.06% | 3.9% |

Chosen wings: A 300, B 300, D 200, E 200, G 400, H 400, I 300

## Development 2022-24 (every setting)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| VIX filter none, same expiry & side no limit, capital Rs 50,000 | 197 | 96.4% | 45,147 | **2.51%** | -34.4% | 41.3% | yes | no |
| VIX filter none, same expiry & side no limit, capital Rs 75,000 | 315 | 96.2% | 71,879 | **2.66%** | -19.2% | 23.3% | yes | yes |
| VIX filter none, same expiry & side no limit, capital Rs 100,000 | 398 | 96.5% | 119,979 | **3.33%** | -50.6% | 5.4% | yes | no |
| VIX filter none, same expiry & side no limit, capital Rs 150,000 | 540 | 96.3% | 186,359 | **3.45%** | -31.4% | 12.9% | yes | no |
| VIX filter none, same expiry & side no limit, capital Rs 200,000 | 606 | 96.7% | 249,126 | **3.46%** | -23.5% | 4.9% | yes | no |
| VIX filter none, same expiry & side max 2, capital Rs 50,000 | 197 | 96.4% | 45,147 | **2.51%** | -34.4% | 41.3% | yes | no |
| VIX filter none, same expiry & side max 2, capital Rs 75,000 | 304 | 96.1% | 71,160 | **2.64%** | -31.5% | 38.7% | yes | no |
| VIX filter none, same expiry & side max 2, capital Rs 100,000 | 342 | 95.6% | 93,745 | **2.60%** | -32.1% | 31.1% | yes | no |
| VIX filter none, same expiry & side max 2, capital Rs 150,000 | 386 | 96.4% | 127,627 | **2.36%** | -21.3% | 16.7% | yes | no |
| VIX filter none, same expiry & side max 2, capital Rs 200,000 | 386 | 96.4% | 127,627 | **1.77%** | -16.0% | 11.8% | yes | yes |
| VIX filter skip under 12, same expiry & side no limit, capital Rs 50,000 | 174 | 96.6% | 42,921 | **2.38%** | -34.4% | 41.3% | yes | no |
| VIX filter skip under 12, same expiry & side no limit, capital Rs 75,000 | 285 | 96.1% | 67,885 | **2.51%** | -19.2% | 23.3% | yes | yes |
| VIX filter skip under 12, same expiry & side no limit, capital Rs 100,000 | 358 | 96.4% | 114,131 | **3.17%** | -50.6% | 5.5% | yes | no |
| VIX filter skip under 12, same expiry & side no limit, capital Rs 150,000 | 483 | 96.1% | 176,149 | **3.26%** | -31.4% | 12.9% | yes | no |
| VIX filter skip under 12, same expiry & side no limit, capital Rs 200,000 | 544 | 96.5% | 238,448 | **3.31%** | -23.5% | 4.9% | yes | no |
| VIX filter skip under 12, same expiry & side max 2, capital Rs 50,000 | 174 | 96.6% | 42,921 | **2.38%** | -34.4% | 41.3% | yes | no |
| VIX filter skip under 12, same expiry & side max 2, capital Rs 75,000 | 274 | 96.0% | 67,167 | **2.49%** | -31.5% | 38.7% | yes | no |
| VIX filter skip under 12, same expiry & side max 2, capital Rs 100,000 | 299 | 95.3% | 86,585 | **2.41%** | -32.1% | 31.1% | yes | no |
| VIX filter skip under 12, same expiry & side max 2, capital Rs 150,000 | 334 | 96.1% | 117,575 | **2.18%** | -21.3% | 16.7% | yes | no |
| VIX filter skip under 12, same expiry & side max 2, capital Rs 200,000 | 334 | 96.1% | 117,575 | **1.63%** | -16.0% | 11.8% | yes | yes |

## Final test 2025 - Nov 2026 (ONCE, the chosen setting)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| R4: VIX filter none, same expiry & side no limit, capital Rs 75,000 | 208 | 96.2% | 47,812 | **2.77%** | -60.8% | 37.4% | yes | no |

# ROI loop R5: capital = largest possible loss, target 5% a month

Best 5 / 4 (2022-24): D, F, A, E, B

## Development 2022-24 (every setting)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| best 5, take none, capital Rs 75,000 | 205 | 96.1% | 113,623 | **4.21%** | -34.2% | 21.7% | yes | no |
| best 5, take none, capital Rs 100,000 | 284 | 96.1% | 121,841 | **3.38%** | -26.2% | 15.8% | yes | no |
| best 5, take none, capital Rs 125,000 | 347 | 96.3% | 168,149 | **3.74%** | -26.6% | 33.4% | yes | no |
| best 5, take none, capital Rs 150,000 | 405 | 96.5% | 211,179 | **3.91%** | -19.3% | 22.8% | yes | yes |
| best 5, take 80%, capital Rs 75,000 | 234 | 97.0% | 128,782 | **4.77%** | -30.6% | 4.6% | yes | no |
| best 5, take 80%, capital Rs 100,000 | 318 | 97.2% | 183,588 | **5.10%** | -21.3% | 11.5% | yes | no |
| best 5, take 80%, capital Rs 125,000 | 394 | 96.2% | 144,274 | **3.21%** | -41.6% | 47.7% | yes | no |
| best 5, take 80%, capital Rs 150,000 | 449 | 96.4% | 178,776 | **3.31%** | -45.6% | 40.9% | yes | no |
| best 4, take none, capital Rs 75,000 | 151 | 94.7% | 37,229 | **1.38%** | -75.3% | 126.4% | NO | no |
| best 4, take none, capital Rs 100,000 | 198 | 94.4% | 95,238 | **2.65%** | -54.5% | 38.2% | yes | no |
| best 4, take none, capital Rs 125,000 | 240 | 95.4% | 158,559 | **3.52%** | -42.3% | 15.1% | yes | no |
| best 4, take none, capital Rs 150,000 | 274 | 95.6% | 223,084 | **4.13%** | -15.7% | 4.9% | yes | yes |
| best 4, take 80%, capital Rs 75,000 | 180 | 96.7% | 86,264 | **3.19%** | -74.0% | 122.7% | yes | no |
| best 4, take 80%, capital Rs 100,000 | 235 | 96.6% | 159,265 | **4.42%** | -53.8% | 37.9% | yes | no |
| best 4, take 80%, capital Rs 125,000 | 281 | 96.4% | 195,697 | **4.35%** | -56.1% | 28.7% | yes | no |
| best 4, take 80%, capital Rs 150,000 | 308 | 95.8% | 183,046 | **3.39%** | -46.3% | 18.4% | yes | no |

## Final test 2025 - Nov 2026 (ONCE, the chosen setting) and the whole 2022 - Nov 2026

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| R5 final: best 4, take none, capital Rs 150,000 | 184 | 95.1% | 169,554 | **4.91%** | -25.8% | 15.9% | yes | no |
| R5 whole period: best 4, take none, capital Rs 150,000 | 458 | 95.4% | 396,615 | **4.48%** | -25.8% | 8.2% | yes | no |

## Verdict, R5 (2 Dec 2026)

Chosen (acceptable in 2022-24): best 4 trades (D, F, A, E), held to expiry, capital Rs 1.5 lakh (capital = largest
possible loss): 4.13% a month in 2022-24; **4.91% in 2025 - Nov 2026** (95.1% won, drawdown 15.9%) but a -25.8%
month; **4.48% a month over the whole 2022 - Nov 2026**. Highest 2022-24 ROI of any R5 setting: best 5, take profit
80%, capital Rs 1 lakh, 5.10% a month, worst month -21.3% (just outside the -20% limit; its 2025-26 result was not
looked at). The grid is noisy (ROI does not rise or fall smoothly with capital), a sign that the differences
between settings are partly luck. An average of 5% a month is NOT reached with the -20% worst-month limit; about
4.5% is.

# ROI loop R6 (owner: worst month -30%)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|
| R6 dev 2022-24: best 5, take 80%, capital Rs 100,000 | 318 | 97.2% | 183,588 | **5.10%** | -21.3% | 11.5% | yes | yes |
| R6 FINAL 2025-26: best 5, take 80%, capital Rs 100,000 | 212 | 96.7% | 104,566 | **4.55%** | -51.2% | 28.5% | yes | no |
| R6 whole period: best 5, take 80%, capital Rs 100,000 | 529 | 97.0% | 288,357 | **4.89%** | -51.2% | 14.1% | yes | no |
By year ROI a month: 2022 8.1%, 2023 1.5%, 2024 5.6%, 2025 5.9%, 2026 2.8%
Losing months: 6 of 59; worst 3: 2026-03 -51k, 2022-01 -21k, 2022-02 -9k

Verdict R6: NOT acceptable in the final test. 2025 - Nov 2026: 4.55% a month, 96.7% won, but March 2026 lost
Rs 51k = -51% of the Rs 1 lakh capital (drawdown 28.5%). Whole period 4.89% a month. Reason: with Rs 1 lakh, a
single spread at its largest loss (Rs 26-32k) is already -26% to -32% of the capital; two in one month is -50%.
Smaller capital raises the average ROI and the bad months together: the trade-off is built into these trades.

# ROI loop R7: falling-market guard, breach exit

Guard days 2022 - Nov 2026: 290.

## Development 2022-24 (every setting)

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable  Trades a month | Skipped for capital |
|---|---|---|---|---|---|---|---|---|---|---|
| best 4, guard off, breach exit off, take none, capital Rs 100,000 | 198 | 94.4% | 95,238 | **2.65%** | -54.5% | 38.2% | yes | no | 5.5 | 44% |
| best 4, guard off, breach exit off, take none, capital Rs 150,000 | 274 | 95.6% | 223,084 | **4.13%** | -15.7% | 4.9% | yes | yes | 7.6 | 23% |
| best 4, guard off, breach exit off, take none, capital Rs 200,000 | 315 | 95.9% | 268,845 | **3.73%** | -25.6% | 3.0% | yes | no | 8.8 | 11% |
| best 4, guard off, breach exit off, take none, capital Rs 250,000 | 345 | 95.7% | 287,793 | **3.20%** | -27.3% | 2.5% | yes | no | 9.6 | 3% |
| best 4, guard off, breach exit off, take 80%, capital Rs 100,000 | 235 | 96.6% | 159,265 | **4.42%** | -53.8% | 37.9% | yes | no | 6.5 | 34% |
| best 4, guard off, breach exit off, take 80%, capital Rs 150,000 | 308 | 95.8% | 183,046 | **3.39%** | -46.3% | 18.4% | yes | no | 8.6 | 13% |
| best 4, guard off, breach exit off, take 80%, capital Rs 200,000 | 340 | 95.6% | 220,517 | **3.06%** | -34.7% | 8.0% | yes | no | 9.4 | 4% |
| best 4, guard off, breach exit off, take 80%, capital Rs 250,000 | 355 | 95.8% | 247,987 | **2.76%** | -27.8% | 3.6% | yes | no | 9.9 | 0% |
| best 4, guard off, breach exit on, take none, capital Rs 100,000 | 207 | 89.4% | 27,429 | **0.76%** | -25.4% | 35.0% | NO | no | 5.8 | 42% |
| best 4, guard off, breach exit on, take none, capital Rs 150,000 | 280 | 90.7% | 80,702 | **1.49%** | -35.2% | 35.8% | yes | no | 7.8 | 21% |
| best 4, guard off, breach exit on, take none, capital Rs 200,000 | 319 | 90.6% | 93,618 | **1.30%** | -28.9% | 32.5% | yes | no | 8.9 | 10% |
| best 4, guard off, breach exit on, take none, capital Rs 250,000 | 345 | 90.7% | 108,874 | **1.21%** | -23.1% | 27.0% | yes | no | 9.6 | 3% |
| best 4, guard off, breach exit on, take 80%, capital Rs 100,000 | 241 | 92.5% | 74,401 | **2.07%** | -39.6% | 52.6% | yes | no | 6.7 | 32% |
| best 4, guard off, breach exit on, take 80%, capital Rs 150,000 | 316 | 91.5% | 67,621 | **1.25%** | -35.4% | 47.0% | yes | no | 8.8 | 11% |
| best 4, guard off, breach exit on, take 80%, capital Rs 200,000 | 344 | 90.7% | 54,155 | **0.75%** | -29.9% | 36.7% | NO | no | 9.6 | 3% |
| best 4, guard off, breach exit on, take 80%, capital Rs 250,000 | 355 | 90.7% | 61,516 | **0.68%** | -23.9% | 28.1% | yes | no | 9.9 | 0% |
| best 4, guard on, breach exit off, take none, capital Rs 100,000 | 194 | 95.4% | 101,492 | **2.82%** | -54.5% | 24.2% | yes | no | 5.4 | 39% |
| best 4, guard on, breach exit off, take none, capital Rs 150,000 | 259 | 95.8% | 192,801 | **3.57%** | -15.7% | 6.0% | yes | yes | 7.2 | 19% |
| best 4, guard on, breach exit off, take none, capital Rs 200,000 | 285 | 95.4% | 209,117 | **2.90%** | -25.6% | 3.2% | yes | no | 7.9 | 11% |
| best 4, guard on, breach exit off, take none, capital Rs 250,000 | 309 | 95.5% | 222,967 | **2.48%** | -27.3% | 2.2% | yes | no | 8.6 | 3% |
| best 4, guard on, breach exit off, take 80%, capital Rs 100,000 | 225 | 96.4% | 160,524 | **4.46%** | -53.8% | 0.0% | yes | no | 6.2 | 29% |
| best 4, guard on, breach exit off, take 80%, capital Rs 150,000 | 287 | 95.8% | 166,148 | **3.08%** | -46.3% | 14.2% | yes | no | 8.0 | 10% |
| best 4, guard on, breach exit off, take 80%, capital Rs 200,000 | 310 | 95.5% | 182,045 | **2.53%** | -34.7% | 9.5% | yes | no | 8.6 | 3% |
| best 4, guard on, breach exit off, take 80%, capital Rs 250,000 | 319 | 95.6% | 192,300 | **2.14%** | -27.8% | 7.6% | yes | no | 8.9 | 0% |
| best 4, guard on, breach exit on, take none, capital Rs 100,000 | 197 | 90.9% | 40,753 | **1.13%** | -25.4% | 21.7% | yes | no | 5.5 | 38% |
| best 4, guard on, breach exit on, take none, capital Rs 150,000 | 259 | 91.5% | 78,796 | **1.46%** | -22.9% | 23.3% | NO | no | 7.2 | 19% |
| best 4, guard on, breach exit on, take none, capital Rs 200,000 | 286 | 90.6% | 67,658 | **0.94%** | -23.6% | 23.1% | NO | no | 7.9 | 10% |
| best 4, guard on, breach exit on, take none, capital Rs 250,000 | 309 | 90.9% | 83,894 | **0.93%** | -18.9% | 19.2% | NO | no | 8.6 | 3% |
| best 4, guard on, breach exit on, take 80%, capital Rs 100,000 | 227 | 93.0% | 72,075 | **2.00%** | -27.8% | 36.9% | yes | no | 6.3 | 29% |
| best 4, guard on, breach exit on, take 80%, capital Rs 150,000 | 288 | 91.7% | 53,484 | **0.99%** | -28.8% | 37.4% | NO | no | 8.0 | 10% |
| best 4, guard on, breach exit on, take 80%, capital Rs 200,000 | 311 | 91.0% | 43,132 | **0.60%** | -24.2% | 25.9% | NO | no | 8.6 | 3% |
| best 4, guard on, breach exit on, take 80%, capital Rs 250,000 | 319 | 90.9% | 45,676 | **0.51%** | -19.4% | 19.8% | NO | no | 8.9 | 0% |
| best 5, guard off, breach exit off, take none, capital Rs 100,000 | 284 | 96.1% | 121,841 | **3.38%** | -26.2% | 15.8% | yes | no | 7.9 | 52% |
| best 5, guard off, breach exit off, take none, capital Rs 150,000 | 405 | 96.5% | 211,179 | **3.91%** | -19.3% | 22.8% | yes | yes | 11.2 | 32% |
| best 5, guard off, breach exit off, take none, capital Rs 200,000 | 484 | 96.5% | 262,149 | **3.64%** | -25.0% | 15.6% | yes | no | 13.4 | 18% |
| best 5, guard off, breach exit off, take none, capital Rs 250,000 | 539 | 96.5% | 303,234 | **3.37%** | -26.5% | 10.6% | yes | no | 15.0 | 9% |
| best 5, guard off, breach exit off, take 80%, capital Rs 100,000 | 318 | 97.2% | 183,588 | **5.10%** | -21.3% | 11.5% | yes | no | 8.8 | 46% |
| best 5, guard off, breach exit off, take 80%, capital Rs 150,000 | 449 | 96.4% | 178,776 | **3.31%** | -45.6% | 40.9% | yes | no | 12.5 | 24% |
| best 5, guard off, breach exit off, take 80%, capital Rs 200,000 | 532 | 96.6% | 246,976 | **3.43%** | -33.3% | 23.0% | yes | no | 14.8 | 10% |
| best 5, guard off, breach exit off, take 80%, capital Rs 250,000 | 575 | 96.7% | 285,361 | **3.17%** | -26.6% | 14.4% | yes | no | 16.0 | 3% |
| best 5, guard off, breach exit on, take none, capital Rs 100,000 | 293 | 92.8% | 55,041 | **1.53%** | -45.2% | 47.7% | yes | no | 8.1 | 51% |
| best 5, guard off, breach exit on, take none, capital Rs 150,000 | 416 | 93.3% | 82,199 | **1.52%** | -46.6% | 47.2% | yes | no | 11.6 | 30% |
| best 5, guard off, breach exit on, take none, capital Rs 200,000 | 492 | 93.1% | 87,920 | **1.22%** | -41.6% | 46.5% | yes | no | 13.7 | 17% |
| best 5, guard off, breach exit on, take none, capital Rs 250,000 | 544 | 93.2% | 110,959 | **1.23%** | -32.1% | 37.1% | yes | no | 15.1 | 8% |
| best 5, guard off, breach exit on, take 80%, capital Rs 100,000 | 329 | 93.6% | 61,049 | **1.70%** | -46.3% | 53.3% | yes | no | 9.1 | 44% |
| best 5, guard off, breach exit on, take 80%, capital Rs 150,000 | 460 | 93.3% | 55,017 | **1.02%** | -47.5% | 62.5% | yes | no | 12.8 | 22% |
| best 5, guard off, breach exit on, take 80%, capital Rs 200,000 | 542 | 93.4% | 80,024 | **1.11%** | -41.6% | 50.2% | yes | no | 15.1 | 8% |
| best 5, guard off, breach exit on, take 80%, capital Rs 250,000 | 580 | 93.3% | 80,803 | **0.90%** | -33.3% | 38.6% | NO | no | 16.1 | 2% |
| best 5, guard on, breach exit off, take none, capital Rs 100,000 | 278 | 96.4% | 97,160 | **2.70%** | -26.2% | 24.4% | yes | no | 7.7 | 47% |
| best 5, guard on, breach exit off, take none, capital Rs 150,000 | 381 | 96.6% | 182,579 | **3.38%** | -15.9% | 8.6% | yes | yes | 10.6 | 27% |
| best 5, guard on, breach exit off, take none, capital Rs 200,000 | 438 | 96.6% | 216,324 | **3.00%** | -25.4% | 5.6% | yes | no | 12.2 | 16% |
| best 5, guard on, breach exit off, take none, capital Rs 250,000 | 477 | 96.4% | 237,429 | **2.64%** | -26.8% | 4.5% | yes | no | 13.2 | 8% |
| best 5, guard on, breach exit off, take 80%, capital Rs 100,000 | 306 | 97.1% | 149,456 | **4.15%** | -21.3% | 19.3% | yes | no | 8.5 | 41% |
| best 5, guard on, breach exit off, take 80%, capital Rs 150,000 | 417 | 96.2% | 149,386 | **2.77%** | -45.6% | 14.9% | yes | no | 11.6 | 20% |
| best 5, guard on, breach exit off, take 80%, capital Rs 200,000 | 481 | 96.5% | 201,202 | **2.79%** | -33.7% | 8.4% | yes | no | 13.4 | 8% |
| best 5, guard on, breach exit off, take 80%, capital Rs 250,000 | 511 | 96.5% | 219,106 | **2.43%** | -27.0% | 6.2% | yes | no | 14.2 | 2% |
| best 5, guard on, breach exit on, take none, capital Rs 100,000 | 282 | 93.6% | 40,062 | **1.11%** | -46.5% | 49.1% | yes | no | 7.8 | 46% |
| best 5, guard on, breach exit on, take none, capital Rs 150,000 | 381 | 93.7% | 68,973 | **1.28%** | -35.8% | 36.6% | NO | no | 10.6 | 27% |
| best 5, guard on, breach exit on, take none, capital Rs 200,000 | 438 | 93.4% | 62,519 | **0.87%** | -34.6% | 38.8% | NO | no | 12.2 | 16% |
| best 5, guard on, breach exit on, take none, capital Rs 250,000 | 478 | 93.1% | 66,463 | **0.74%** | -27.7% | 32.1% | NO | no | 13.3 | 8% |
| best 5, guard on, breach exit on, take 80%, capital Rs 100,000 | 309 | 93.5% | 43,185 | **1.20%** | -43.8% | 39.0% | NO | no | 8.6 | 41% |
| best 5, guard on, breach exit on, take 80%, capital Rs 150,000 | 417 | 93.3% | 24,080 | **0.45%** | -43.7% | 57.5% | NO | no | 11.6 | 20% |
| best 5, guard on, breach exit on, take 80%, capital Rs 200,000 | 481 | 93.3% | 45,316 | **0.63%** | -35.3% | 42.8% | NO | no | 13.4 | 8% |
| best 5, guard on, breach exit on, take 80%, capital Rs 250,000 | 512 | 93.2% | 40,588 | **0.45%** | -28.2% | 32.8% | NO | no | 14.2 | 2% |

## Final test 2025 - Nov 2026 (ONCE, the chosen setting) and the whole period

| Setting | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable  Trades a month | Skipped for capital |
|---|---|---|---|---|---|---|---|---|---|---|
| R7 final: best 4, guard off, breach exit off, take none, capital Rs 150,000 | 184 | 95.1% | 169,554 | **4.91%** | -25.8% | 15.9% | yes | no | 8.0 | 16% |
| R7 whole period: best 4, guard off, breach exit off, take none, capital Rs 150,000 | 458 | 95.4% | 396,615 | **4.48%** | -25.8% | 8.2% | yes | no | 7.8 | 20% |

## Verdict, R7 (2 Dec 2026)

Neither fix helps; both were measured on every trade of 2022 - Nov 2026:
- Breach exit (close when NIFTY closes through the sold strike): 58 trades breached; **36 of them recovered and
  won if held**. Closing at the breach turned their Rs -1.82 lakh into Rs -5.11 lakh (closing prices after a
  breach carry a fear premium). ROI fell to about 1.5% a month and bad months got WORSE (-35% to -47%).
- Falling-market guard: the 125 put spreads it blocks won 96% and made Rs +1.14 lakh (premium is richest after a
  fall). ROI fell 3.9-4.1% -> 3.4-3.6%; the worst 2022-24 month did not improve at Rs 1.5 lakh.
Chosen again: best 4, held, Rs 1.5 lakh (same as R5): 4.9% a month 2025-26, worst month -25.8%; 4.5% whole period.
More capital takes more trades (skipped for capital: Rs 1 lakh 44%, 1.5 lakh 23%, 2 lakh 11%, 2.5 lakh 3%) but
the worst month stays -16% to -27% at every size: more trades open = more losers in the same crash.
ROOT CAUSE of the bad months: several capped spreads reaching their largest loss in one sharp fall. With closing
prices only, every exit or filter tried costs more than it saves; only intraday exits could change that.

# ROI loop L1: portfolio capital + richer trades only

Ranked (2022-24 return on capital): D, F, A, E, B, I, G, H, C. 192 settings, 36 development months.

## Development 2022-24: the 15 best acceptable settings

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|
| portfolio, all spreads, credit >= 5%, Rs 100,000, hold | 123 | 3.4 | 95.1% | 219,969 | **6.11%** | -13.9% | 7.9% | yes | yes |
| portfolio, all spreads, credit >= 5%, Rs 100,000, take 80% | 136 | 3.8 | 95.6% | 201,525 | **5.60%** | -17.5% | 12.9% | yes | yes |
| portfolio, best 5, credit >= 5%, Rs 100,000, hold | 112 | 3.1 | 95.5% | 200,411 | **5.57%** | -13.9% | 8.0% | yes | yes |
| portfolio, best 6, credit >= 5%, Rs 100,000, hold | 112 | 3.1 | 95.5% | 198,633 | **5.52%** | -13.9% | 8.1% | yes | yes |
| portfolio, best 5, credit >= 5%, Rs 100,000, take 80% | 126 | 3.5 | 96.0% | 185,650 | **5.16%** | -17.5% | 12.9% | yes | yes |
| portfolio, all spreads, credit >= 0%, Rs 150,000, hold | 571 | 15.9 | 96.3% | 278,406 | **5.16%** | -17.2% | 20.1% | yes | yes |
| portfolio, best 6, credit >= 5%, Rs 100,000, take 80% | 125 | 3.5 | 96.0% | 182,240 | **5.06%** | -17.5% | 12.9% | yes | yes |
| portfolio, all spreads, credit >= 5%, Rs 150,000, hold | 154 | 4.3 | 94.8% | 272,016 | **5.04%** | -3.2% | 3.1% | yes | yes |
| sum, best 4, credit >= 5%, Rs 100,000, take 80% | 109 | 3.0 | 96.3% | 179,751 | **4.99%** | -14.6% | 14.2% | yes | yes |
| portfolio, all spreads, credit >= 0%, Rs 200,000, hold | 665 | 18.5 | 96.4% | 354,460 | **4.92%** | -9.9% | 10.3% | yes | yes |
| sum, all spreads, credit >= 5%, Rs 100,000, hold | 104 | 2.9 | 95.2% | 177,166 | **4.92%** | -18.9% | 11.8% | yes | yes |
| portfolio, all spreads, credit >= 5%, Rs 150,000, take 80% | 168 | 4.7 | 95.2% | 264,441 | **4.90%** | -6.2% | 4.5% | yes | yes |
| portfolio, all spreads, credit >= 4%, Rs 150,000, take 80% | 229 | 6.4 | 94.3% | 261,906 | **4.85%** | -14.5% | 3.7% | yes | yes |
| portfolio, all spreads, credit >= 3%, Rs 150,000, hold | 253 | 7.0 | 93.7% | 260,481 | **4.82%** | -18.2% | 21.4% | yes | yes |
| portfolio, all spreads, credit >= 4%, Rs 150,000, hold | 209 | 5.8 | 93.3% | 260,395 | **4.82%** | -13.8% | 2.8% | yes | yes |

## Development: best per capital rule (acceptable or not)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|
| sum, best 5, credit >= 0%, Rs 100,000, take 80% | 318 | 8.8 | 97.2% | 183,588 | **5.10%** | -21.3% | 11.5% | yes | no |
| portfolio, all spreads, credit >= 5%, Rs 100,000, hold | 123 | 3.4 | 95.1% | 219,969 | **6.11%** | -13.9% | 7.9% | yes | yes |

## Final 2025 - Nov 2026 (ONCE) and the whole period

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|
| L1 FINAL: portfolio, all spreads, credit >= 5%, Rs 100,000, hold | 87 | 3.8 | 94.3% | 146,442 | **6.37%** | -16.6% | 9.6% | yes | yes |
| L1 whole period: portfolio, all spreads, credit >= 5%, Rs 100,000, hold | 210 | 3.6 | 94.8% | 368,328 | **6.24%** | -16.6% | 7.9% | yes | yes |
| R5 final (for comparison): sum, best 4, credit >= 0%, Rs 150,000, hold | 184 | 8.0 | 95.1% | 169,554 | **4.91%** | -25.8% | 15.9% | yes | no |

# ROI loop L2: portfolio capital, wider filter and capital grid

Ranked (2022-24 return on capital): D, F, A, E, B, I, G, H, C. 144 settings, 36 development months.

## Development 2022-24: the 15 best acceptable settings

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|
| portfolio, all spreads, credit >= 5%, Rs 100,000, hold | 123 | 3.4 | 95.1% | 219,969 | **6.11%** | -13.9% | 7.9% | yes | yes |
| portfolio, all spreads, credit >= 5%, Rs 100,000, take 80% | 136 | 3.8 | 95.6% | 201,525 | **5.60%** | -17.5% | 12.9% | yes | yes |
| portfolio, best 5, credit >= 5%, Rs 100,000, hold | 112 | 3.1 | 95.5% | 200,411 | **5.57%** | -13.9% | 8.0% | yes | yes |
| portfolio, all spreads, credit >= 5%, Rs 125,000, hold | 143 | 4.0 | 95.1% | 244,023 | **5.42%** | -7.3% | 7.1% | yes | yes |
| portfolio, all spreads, credit >= 2%, Rs 150,000, hold | 304 | 8.4 | 94.7% | 281,716 | **5.22%** | -17.4% | 20.2% | yes | yes |
| portfolio, all spreads, credit >= 5%, Rs 125,000, take 80% | 155 | 4.3 | 95.5% | 232,296 | **5.16%** | -11.7% | 8.6% | yes | yes |
| portfolio, best 5, credit >= 5%, Rs 100,000, take 80% | 126 | 3.5 | 96.0% | 185,650 | **5.16%** | -17.5% | 12.9% | yes | yes |
| portfolio, all spreads, credit >= 0%, Rs 150,000, hold | 571 | 15.9 | 96.3% | 278,406 | **5.16%** | -17.2% | 20.1% | yes | yes |
| portfolio, all spreads, credit >= 5%, Rs 150,000, hold | 154 | 4.3 | 94.8% | 272,016 | **5.04%** | -3.2% | 3.1% | yes | yes |
| portfolio, best 5, credit >= 5%, Rs 125,000, hold | 132 | 3.7 | 95.5% | 222,354 | **4.94%** | -5.8% | 5.6% | yes | yes |
| portfolio, all spreads, credit >= 0%, Rs 200,000, hold | 665 | 18.5 | 96.4% | 354,460 | **4.92%** | -9.9% | 10.3% | yes | yes |
| portfolio, all spreads, credit >= 5%, Rs 150,000, take 80% | 168 | 4.7 | 95.2% | 264,441 | **4.90%** | -6.2% | 4.5% | yes | yes |
| portfolio, best 5, credit >= 5%, Rs 125,000, take 80% | 144 | 4.0 | 95.8% | 216,864 | **4.82%** | -11.7% | 7.3% | yes | yes |
| portfolio, best 5, credit >= 2%, Rs 150,000, hold | 267 | 7.4 | 95.5% | 260,232 | **4.82%** | -17.4% | 20.4% | yes | yes |
| portfolio, best 5, credit >= 0%, Rs 150,000, hold | 474 | 13.2 | 96.6% | 256,006 | **4.74%** | -17.2% | 20.1% | yes | yes |

## Development: best per capital rule (acceptable or not)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|
| portfolio, all spreads, credit >= 5%, Rs 75,000, take 80% | 108 | 3.0 | 95.4% | 165,310 | **6.12%** | -30.3% | 16.1% | yes | no |

## Final 2025 - Nov 2026 (ONCE each) and the whole period

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|
| L2 best ROI (dev): portfolio, all spreads, credit >= 5%, Rs 100,000, hold | 123 | 3.4 | 95.1% | 219,969 | **6.11%** | -13.9% | 7.9% | yes | yes |
| L2 best ROI FINAL: portfolio, all spreads, credit >= 5%, Rs 100,000, hold | 87 | 3.8 | 94.3% | 146,442 | **6.37%** | -16.6% | 9.6% | yes | yes |
| L2 best ROI whole period: portfolio, all spreads, credit >= 5%, Rs 100,000, hold | 210 | 3.6 | 94.8% | 368,328 | **6.24%** | -16.6% | 7.9% | yes | yes |
| L2 frequent (dev): portfolio, all spreads, credit >= 0%, Rs 150,000, hold | 571 | 15.9 | 96.3% | 278,406 | **5.16%** | -17.2% | 20.1% | yes | yes |
| L2 frequent FINAL: portfolio, all spreads, credit >= 0%, Rs 150,000, hold | 373 | 16.2 | 96.2% | 223,192 | **6.47%** | -20.6% | 10.9% | yes | no |
| L2 frequent whole period: portfolio, all spreads, credit >= 0%, Rs 150,000, hold | 944 | 16.0 | 96.3% | 505,761 | **5.71%** | -20.6% | 20.1% | yes | no |

## L1 / L2 verdict

- **Best ROI (passes everything, 2025 - Nov 2026): portfolio capital, all attached spreads, only trades whose credit is
  at least 5% of the capital they lock, Rs 1 lakh, hold: 6.37% a month (whole period 6.24%), worst month -16.6%,
  94% won, about 4 trades a month.**
- Frequent (16 trades a month, no credit filter, Rs 1.5 lakh): 6.47% a month in 2025-26 but its worst month was
  -20.6%, just past the -20% limit: NOT acceptable as chosen. Choosing a larger capital for it now would use the
  final period to choose, so that one can only be judged in live paper trading.
- Both depend on the portfolio-capital ASSUMPTION (put and call spreads on one expiry offset). Check with Kotak's
  margin calculator before any live use. The 2025-26 period has been used by several rounds: live paper is the real test.

# ROI loop L3: narrower wings

160 settings; portfolio capital, all attached spreads, hold.

## Development 2022-24: the 15 best acceptable settings

| Setting | Trades | A month | Won | Net Rs | ROI a month | ROI at 2 pts | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|---|
| wing own, credit >= 5%, Rs 100,000, credit first | 123 | 3.4 | 95.1% | 222,511 | **6.18%** | 5.30% | -13.9% | 7.8% | yes | yes |
| wing own, credit >= 5%, Rs 100,000, rank first | 123 | 3.4 | 95.1% | 219,969 | **6.11%** | 5.23% | -13.9% | 7.9% | yes | yes |
| wing own, credit >= 5%, Rs 125,000, rank first | 143 | 4.0 | 95.1% | 244,023 | **5.42%** | 4.60% | -7.3% | 7.1% | yes | yes |
| wing own, credit >= 5%, Rs 125,000, credit first | 143 | 4.0 | 95.1% | 244,023 | **5.42%** | 4.60% | -7.3% | 7.1% | yes | yes |
| wing own, credit >= 0%, Rs 150,000, rank first | 571 | 15.9 | 96.3% | 278,406 | **5.16%** | 2.30% | -17.2% | 20.1% | yes | yes |
| wing own, credit >= 0%, Rs 150,000, credit first | 571 | 15.9 | 96.3% | 278,406 | **5.16%** | 2.30% | -17.2% | 20.1% | yes | yes |
| wing 300, credit >= 5%, Rs 100,000, rank first | 205 | 5.7 | 92.2% | 183,588 | **5.10%** | 3.63% | -15.4% | 5.1% | yes | yes |
| wing 300, credit >= 5%, Rs 100,000, credit first | 205 | 5.7 | 92.2% | 183,588 | **5.10%** | 3.63% | -15.4% | 5.1% | yes | yes |
| wing own, credit >= 5%, Rs 150,000, rank first | 154 | 4.3 | 94.8% | 272,016 | **5.04%** | 4.30% | -3.2% | 3.1% | yes | yes |
| wing own, credit >= 5%, Rs 150,000, credit first | 154 | 4.3 | 94.8% | 272,016 | **5.04%** | 4.30% | -3.2% | 3.1% | yes | yes |
| wing 300, credit >= 5%, Rs 125,000, rank first | 228 | 6.3 | 93.0% | 224,688 | **4.99%** | 3.68% | -12.3% | 4.2% | yes | yes |
| wing 300, credit >= 5%, Rs 125,000, credit first | 228 | 6.3 | 93.0% | 224,688 | **4.99%** | 3.68% | -12.3% | 4.2% | yes | yes |
| wing 300, credit >= 5%, Rs 150,000, rank first | 240 | 6.7 | 93.3% | 246,664 | **4.57%** | 3.42% | -10.3% | 3.7% | yes | yes |
| wing 300, credit >= 5%, Rs 150,000, credit first | 240 | 6.7 | 93.3% | 246,664 | **4.57%** | 3.42% | -10.3% | 3.7% | yes | yes |
| wing 300, credit >= 8%, Rs 75,000, credit first | 97 | 2.7 | 91.8% | 121,557 | **4.50%** | 3.57% | -6.9% | 6.8% | yes | yes |

## Development: highest ROI acceptable or not

| Setting | Trades | A month | Won | Net Rs | ROI a month | ROI at 2 pts | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|---|
| wing 300, credit >= 0%, Rs 75,000, rank first | 434 | 12.1 | 95.9% | 171,829 | **6.36%** | 2.04% | -22.7% | 27.1% | yes | no |

## Best acceptable per wing (development)

| Setting | Trades | A month | Won | Net Rs | ROI a month | ROI at 2 pts | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|---|
| wing own, credit >= 5%, Rs 100,000, credit first | 123 | 3.4 | 95.1% | 222,511 | **6.18%** | 5.30% | -13.9% | 7.8% | yes | yes |
| wing 300, credit >= 5%, Rs 100,000, rank first | 205 | 5.7 | 92.2% | 183,588 | **5.10%** | 3.63% | -15.4% | 5.1% | yes | yes |
| wing 200, credit >= 8%, Rs 75,000, rank first | 138 | 3.8 | 92.8% | 119,854 | **4.44%** | 3.11% | -1.7% | 1.0% | yes | yes |
| wing 100, credit >= 8%, Rs 75,000, rank first | 160 | 4.4 | 93.1% | 67,982 | **2.52%** | 0.99% | -0.0% | 0.0% | yes | yes |

## Final 2025 - Nov 2026 (ONCE each) and the whole period

| Setting | Trades | A month | Won | Net Rs | ROI a month | ROI at 2 pts | Worst month | Max drawdown | Every year + | OK |
|---|---|---|---|---|---|---|---|---|---|---|
| L3 best ROI (dev): wing own, credit >= 5%, Rs 100,000, credit first | 123 | 3.4 | 95.1% | 222,511 | **6.18%** | 5.30% | -13.9% | 7.8% | yes | yes |
| L3 best ROI FINAL: wing own, credit >= 5%, Rs 100,000, credit first | 87 | 3.8 | 94.3% | 146,442 | **6.37%** | 5.37% | -16.6% | 9.6% | yes | yes |
| L3 best ROI whole period: wing own, credit >= 5%, Rs 100,000, credit first | 210 | 3.6 | 94.8% | 370,871 | **6.29%** | 5.36% | -16.6% | 7.8% | yes | yes |
| L3 frequent (dev): wing own, credit >= 0%, Rs 150,000, rank first | 571 | 15.9 | 96.3% | 278,406 | **5.16%** | 2.30% | -17.2% | 20.1% | yes | yes |
| L3 frequent FINAL: wing own, credit >= 0%, Rs 150,000, rank first | 373 | 16.2 | 96.2% | 223,192 | **6.47%** | 3.52% | -20.6% | 10.9% | yes | no |
| L3 frequent whole period: wing own, credit >= 0%, Rs 150,000, rank first | 944 | 16.0 | 96.3% | 505,761 | **5.71%** | 2.81% | -20.6% | 20.1% | yes | no |

Stopping rule: best development ROI 6.18% does not beat L2 (6.11%) by 0.5 point.

## L3 verdict and the loop's stopping point

- Narrower wings do not help: 300 / 200 / 100-point wings pay the same slippage on a smaller credit (100-point
  wings: 2.5% a month). The card's own wing stays best. Best L3 = L1 (6.18% dev, 6.37% final, worst -16.6%).
- The pre-registered stopping rule fired (no 0.5-point gain over L2). Ceiling found under the owner's rules
  (1 lot, loss cap Rs 31,500, worst month -20%, 90%+ won, profitable at 2 points): about 6.2-6.4% a month,
  about 4 trades a month, IF the broker counts capital as a portfolio (to confirm).
- The only settings above that (6.4% dev with Rs 75k) break the worst-month and drawdown limits.
