# Bearish-day strategy loop log (development, Oct 2022-Dec 2024)

Made by `tools/bearish_loop.py`; plan `docs/BEARISH_95_PLAN.md`. Bearish calls: development 98, final 149. Option entry prices are estimates. Lot 65.
Call volatility ratios (implied / VIX, by distance above NIFTY, learned 2022-24): {0.0: 0.853, 0.005: 0.842, 0.0075: 0.837, 0.01: 0.841, 0.015: 0.862, 0.02: 0.923, 0.03: 1.126}.

## F1 every bearish call (98 calls)

Settings passing development (95%+ won, profit, 30+ trades): **5**.

Top 5 by win rate among profitable settings (30+ trades), per family:

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 |
|---|---|---|---|---|---|---|---|---|
| A | bear call spread 1.0% above, 200 pts, E1 | 83 | 86.7% | 3,058 | 909 | -5,674 | -12,117 | 9 |
| A | bear call spread 0.75% above, 200 pts, E1 | 84 | 85.7% | 17,420 | 1,347 | -6,628 | -12,252 | 12 |
| A | bear call spread 0.75% above, 100 pts, E1 | 84 | 85.7% | 5,037 | 848 | -4,666 | -5,993 | 12 |
| A | bear call spread 1.5% above, 200 pts, E1 | 70 | 78.6% | 2,610 | 611 | -2,065 | -12,086 | 4 |
| A | bear call spread 2.0% above, 100 pts, E1 | 56 | 76.8% | 3,900 | 296 | -681 | -6,093 | 2 |
| B | naked call 2.0% above, E1 | 56 | 96.4% | 34,763 | 827 | -4,935 | -8,180 | 2 |
| B | naked call 3.0% above, E1 | 49 | 95.9% | 31,302 | 666 | -0 | -0 | 0 |
| B | naked call 3.0% above, E3 | 49 | 95.9% | 31,302 | 666 | -0 | -0 | 0 |
| B | naked call 2.5% above, E1 | 46 | 95.7% | 23,743 | 540 | -3 | -3 | 0 |
| B | naked call 2.5% above, E3 | 46 | 95.7% | 23,743 | 540 | -3 | -3 | 0 |
| C | short weakest share, target 1.0%, stop none | 98 | 49.0% | 1,141 | 350 | -313 | -1,711 | 15 |

## F2 expiry within 2 trading days (68 calls)

Settings passing development (95%+ won, profit, 30+ trades): **0**.

Top 5 by win rate among profitable settings (30+ trades), per family:

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 |
|---|---|---|---|---|---|---|---|---|
| A | bear call spread 0.75% above, 200 pts, E1 | 54 | 90.7% | 15,068 | 925 | -6,054 | -12,252 | 5 |
| A | bear call spread 0.75% above, 200 pts, E3 | 54 | 90.7% | 11,661 | 925 | -6,735 | -12,252 | 5 |
| A | bear call spread 0.75% above, 100 pts, E1 | 54 | 90.7% | 6,742 | 605 | -4,578 | -5,993 | 5 |
| A | bear call spread 0.75% above, 100 pts, E3 | 54 | 90.7% | 6,097 | 605 | -4,707 | -5,993 | 5 |
| A | bear call spread 1.0% above, 200 pts, E1 | 53 | 90.6% | 5,255 | 553 | -4,259 | -12,117 | 3 |
| B | naked call 1.0% above, E1 | 53 | 94.3% | 25,425 | 919 | -6,849 | -12,016 | 3 |
| B | naked call 0.75% above, E1 | 54 | 92.6% | 34,766 | 1,359 | -8,301 | -17,839 | 4 |
| B | naked call 0.75% above, E3 | 54 | 92.6% | 26,185 | 1,359 | -10,446 | -17,839 | 4 |
| B | naked call 1.5% above, E1 | 40 | 92.5% | 17,195 | 620 | -1,919 | -5,749 | 1 |
| B | naked call 1.5% above, E3 | 40 | 92.5% | 17,195 | 620 | -1,919 | -5,749 | 1 |
| C | short weakest share, target 1.0%, stop none | 68 | 52.9% | 2,619 | 340 | -300 | -1,711 | 8 |
| C | short middle share, target 1.0%, stop 2.0 | 68 | 38.2% | 663 | 342 | -196 | -683 | 9 |
| C | short middle share, target 1.0%, stop none | 68 | 38.2% | 663 | 342 | -196 | -683 | 9 |

## F3 previous VIX 18 or less (95 calls)

Settings passing development (95%+ won, profit, 30+ trades): **5**.

Top 5 by win rate among profitable settings (30+ trades), per family:

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 |
|---|---|---|---|---|---|---|---|---|
| A | bear call spread 0.75% above, 200 pts, E1 | 81 | 86.4% | 15,906 | 1,344 | -7,105 | -12,252 | 11 |
| A | bear call spread 0.75% above, 100 pts, E1 | 81 | 86.4% | 6,069 | 847 | -4,837 | -5,993 | 11 |
| A | bear call spread 1.0% above, 200 pts, E1 | 80 | 86.2% | 57 | 905 | -5,674 | -12,117 | 9 |
| A | bear call spread 2.0% above, 100 pts, E1 | 54 | 75.9% | 2,295 | 272 | -681 | -6,093 | 2 |
| A | bear call spread 0.5% above, 200 pts, E1 | 88 | 75.0% | 27,239 | 1,927 | -4,544 | -11,678 | 16 |
| B | naked call 2.0% above, E1 | 54 | 96.3% | 28,126 | 731 | -4,935 | -8,180 | 2 |
| B | naked call 3.0% above, E1 | 47 | 95.7% | 25,647 | 570 | -0 | -0 | 0 |
| B | naked call 3.0% above, E3 | 47 | 95.7% | 25,647 | 570 | -0 | -0 | 0 |
| B | naked call 2.5% above, E1 | 44 | 95.5% | 19,027 | 453 | -3 | -3 | 0 |
| B | naked call 2.5% above, E3 | 44 | 95.5% | 19,027 | 453 | -3 | -3 | 0 |
| C | short weakest share, target 1.0%, stop none | 95 | 48.4% | 353 | 344 | -316 | -1,711 | 15 |

## F4 strong calls only (NIFTY -1.0% or lower at the call) (15 calls)

Settings passing development (95%+ won, profit, 30+ trades): **0**.

Top 5 by win rate among profitable settings (30+ trades), per family:

None profitable with 30+ trades.

## F5 calls at 14:00 or later (39 calls)

Settings passing development (95%+ won, profit, 30+ trades): **0**.

Top 5 by win rate among profitable settings (30+ trades), per family:

None profitable with 30+ trades.

## F6 calls before 12:00 (28 calls)

Settings passing development (95%+ won, profit, 30+ trades): **0**.

Top 5 by win rate among profitable settings (30+ trades), per family:

None profitable with 30+ trades.

## F7 expiry within 2 days and VIX 18 or less (65 calls)

Settings passing development (95%+ won, profit, 30+ trades): **0**.

Top 5 by win rate among profitable settings (30+ trades), per family:

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 |
|---|---|---|---|---|---|---|---|---|
| A | bear call spread 0.75% above, 200 pts, E1 | 51 | 92.2% | 13,554 | 903 | -7,224 | -12,252 | 4 |
| A | bear call spread 0.75% above, 200 pts, E3 | 51 | 92.2% | 10,148 | 903 | -8,075 | -12,252 | 4 |
| A | bear call spread 0.75% above, 100 pts, E1 | 51 | 92.2% | 7,774 | 593 | -5,028 | -5,993 | 4 |
| A | bear call spread 0.75% above, 100 pts, E3 | 51 | 92.2% | 7,129 | 593 | -5,189 | -5,993 | 4 |
| A | bear call spread 0.75% above, 50 pts, E3 | 51 | 90.2% | 3,061 | 297 | -2,119 | -3,005 | 4 |
| B | naked call 1.5% above, E1 | 37 | 94.6% | 8,755 | 415 | -2,877 | -5,749 | 1 |
| B | naked call 1.5% above, E3 | 37 | 94.6% | 8,755 | 415 | -2,877 | -5,749 | 1 |
| B | naked call 1.0% above, E1 | 50 | 94.0% | 15,327 | 763 | -6,849 | -12,016 | 3 |
| B | naked call 0.75% above, E1 | 51 | 92.2% | 25,743 | 1,254 | -8,301 | -17,839 | 4 |
| B | naked call 0.75% above, E3 | 51 | 92.2% | 17,162 | 1,254 | -10,446 | -17,839 | 4 |
| C | short weakest share, target 1.0%, stop none | 65 | 52.3% | 1,831 | 331 | -304 | -1,711 | 8 |
| C | short middle share, target 1.0%, stop 2.0 | 65 | 35.4% | 88 | 362 | -196 | -683 | 9 |
| C | short middle share, target 1.0%, stop none | 65 | 35.4% | 88 | 362 | -196 | -683 | 9 |

