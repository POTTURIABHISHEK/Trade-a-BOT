# Bullish-day strategy loop log (development, Oct 2022-Dec 2024)

Made by `tools/bullish_loop.py`; plan `docs/BULLISH_95_PLAN.md`. Bullish calls: development 142, final 156. Option entry prices are estimates. Lot 65.

## F1 every bullish call (142 calls)

Settings passing development (95%+ won, profit, 30+ trades): **2**.

Top 5 by win rate among profitable settings, per family:

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 |
|---|---|---|---|---|---|---|---|---|
| A | spread 1.5% below, 200 pts, E1 | 109 | 89.9% | 38,701 | 634 | -2,127 | -12,194 | 6 |
| A | spread 1.0% below, 200 pts, E1 | 119 | 88.2% | 27,838 | 977 | -5,339 | -11,994 | 10 |
| A | spread 1.5% below, 200 pts, E3 | 109 | 88.1% | 29,025 | 619 | -2,338 | -6,943 | 8 |
| A | spread 0.75% below, 200 pts, E1 | 121 | 86.8% | 30,199 | 1,263 | -6,403 | -11,276 | 13 |
| A | spread 0.75% below, 100 pts, E1 | 121 | 86.0% | 13,557 | 772 | -3,925 | -6,002 | 15 |
| B | naked put 2.0% below, E1 | 106 | 98.1% | 106,149 | 1,094 | -3,814 | -7,621 | 1 |
| B | naked put 2.0% below, E3 | 106 | 96.2% | 36,295 | 1,035 | -17,321 | -51,720 | 3 |
| B | naked put 1.5% below, E1 | 109 | 92.7% | 123,830 | 1,417 | -2,408 | -13,752 | 3 |
| B | naked put 1.5% below, E3 | 109 | 90.8% | 40,796 | 1,358 | -9,360 | -58,906 | 6 |
| B | naked put 1.0% below, E1 | 119 | 90.8% | 143,942 | 1,988 | -6,431 | -19,447 | 9 |

## F2 expiry within 2 trading days (80 calls)

Settings passing development (95%+ won, profit, 30+ trades): **5**.

Top 5 by win rate among profitable settings, per family:

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 |
|---|---|---|---|---|---|---|---|---|
| A | spread 1.0% below, 200 pts, E1 | 57 | 91.2% | 32,391 | 666 | -445 | -2,056 | 1 |
| A | spread 0.75% below, 200 pts, E1 | 59 | 89.8% | 38,668 | 934 | -1,806 | -5,144 | 3 |
| A | spread 0.75% below, 100 pts, E1 | 59 | 89.8% | 17,645 | 579 | -2,176 | -5,683 | 4 |
| A | spread 1.0% below, 200 pts, E3 | 57 | 89.5% | 27,493 | 633 | -802 | -2,592 | 2 |
| A | spread 1.5% below, 200 pts, E1 | 47 | 89.4% | 16,724 | 405 | -59 | -88 | 0 |
| B | naked put 2.0% below, E1 | 44 | 97.7% | 23,868 | 555 | -6 | -6 | 0 |
| B | naked put 2.0% below, E3 | 44 | 97.7% | 23,868 | 555 | -6 | -6 | 0 |
| B | naked put 1.0% below, E1 | 57 | 96.5% | 63,710 | 1,182 | -646 | -1,287 | 1 |
| B | naked put 1.5% below, E1 | 47 | 95.7% | 35,766 | 795 | -5 | -7 | 0 |
| B | naked put 1.5% below, E3 | 47 | 95.7% | 35,766 | 795 | -5 | -7 | 0 |

## F3 previous VIX 18 or less (132 calls)

Settings passing development (95%+ won, profit, 30+ trades): **2**.

Top 5 by win rate among profitable settings, per family:

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 |
|---|---|---|---|---|---|---|---|---|
| A | spread 1.5% below, 200 pts, E1 | 100 | 89.0% | 29,747 | 597 | -2,127 | -12,194 | 6 |
| A | spread 1.5% below, 200 pts, E3 | 100 | 88.0% | 28,768 | 593 | -1,954 | -6,423 | 7 |
| A | spread 1.0% below, 200 pts, E1 | 110 | 87.3% | 17,863 | 965 | -5,339 | -11,994 | 10 |
| A | spread 0.75% below, 200 pts, E1 | 112 | 86.6% | 19,138 | 1,226 | -6,651 | -11,276 | 12 |
| A | spread 1.0% below, 200 pts, E3 | 110 | 86.4% | 31,163 | 966 | -4,041 | -8,885 | 11 |
| B | naked put 2.0% below, E1 | 97 | 97.9% | 83,947 | 964 | -3,814 | -7,621 | 1 |
| B | naked put 2.0% below, E3 | 97 | 96.9% | 71,284 | 945 | -5,854 | -12,715 | 2 |
| B | naked put 1.5% below, E1 | 100 | 92.0% | 97,567 | 1,270 | -2,408 | -13,752 | 3 |
| B | naked put 1.5% below, E3 | 100 | 91.0% | 80,136 | 1,262 | -3,855 | -9,840 | 5 |
| B | naked put 1.0% below, E1 | 110 | 90.0% | 110,971 | 1,835 | -6,431 | -19,447 | 9 |

## F4 strong calls only (NIFTY +1.0% or more at the call) (17 calls)

Settings passing development (95%+ won, profit, 30+ trades): **0**.

Top 5 by win rate among profitable settings, per family:

None profitable.

