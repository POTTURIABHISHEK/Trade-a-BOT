# Bearish round 4: profit with a capped loss

Made by `tools/bearish_loop4.py`; plan `docs/BEARISH_95_PLAN.md` (Round 4). Pass = profit after charges, worst trade Rs -5,000 or better, 75%+ won, 30+ trades. Every option trade is capped at Rs 5,000 by construction. Development Oct 2022-Dec 2024 (98 bearish calls). Entry prices are estimates.

## A. Bear call spread + early exit: development

Settings: 72. Passing development: **5**.

Most profitable settings (30+ trades, worst within Rs 5,000):

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Pass |
|---|---|---|---|---|---|---|---|---|
| A | bear call spread 0.5% above, 50 pts, E4 [F2 expiry within 2 trading days] | 55 | 80.0% | 4,001 | 549 | -1,832 | -2,778 | YES |
| A | bear call spread 0.5% above, 50 pts, E1 [F2 expiry within 2 trading days] | 55 | 80.0% | 2,008 | 549 | -2,013 | -2,778 | YES |
| A | bear call spread 1.5% above, 50 pts, E1 [F1 every bearish call] | 50 | 94.0% | 715 | 202 | -2,933 | -3,062 | YES |
| A | bear call spread 0.75% above, 50 pts, E4 [F2 expiry within 2 trading days] | 53 | 88.7% | 688 | 297 | -2,215 | -3,005 | YES |
| A | bear call spread 0.75% above, 50 pts, E1 [F2 expiry within 2 trading days] | 53 | 90.6% | 588 | 302 | -2,779 | -3,005 | YES |

**Chosen on development:** bear call spread 0.5% above, 50 pts, E4 [F2 expiry within 2 trading days].

2025-26 (third look for bearish options):

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Pass |
|---|---|---|---|---|---|---|---|---|
| A | chosen setting | 69 | 68.1% | -13,269 | 598 | -1,880 | -2,657 | no |
| A | same, volatility x0.8 | 67 | 67.2% | -23,346 | 465 | -2,012 | -2,831 | no |
| A | same, volatility x1.2 | 73 | 68.5% | -8,282 | 678 | -1,834 | -2,930 | no |
| A | same, 2 points per fill | 67 | 67.2% | -22,860 | 492 | -2,045 | -2,787 | no |

## B. Buy a put: development

Settings: 27. Passing development: **0**.

Most profitable settings (30+ trades, worst within Rs 5,000):

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Pass |
|---|---|---|---|---|---|---|---|---|
| B | buy put 0.5% below, X3 [F2 expiry within 2 trading days] | 66 | 22.7% | 72,090 | 9,570 | -1,401 | -3,703 | no |
| B | buy put 0.5% below, X3 [F3 previous VIX 18 or less] | 82 | 19.5% | 48,697 | 10,598 | -1,831 | -4,509 | no |
| B | buy put 0.5% below, X3 [F1 every bearish call] | 83 | 19.3% | 47,327 | 10,598 | -1,824 | -4,509 | no |
| B | buy put 1.0% below, X3 [F2 expiry within 2 trading days] | 67 | 11.9% | 23,732 | 9,206 | -846 | -4,590 | no |
| B | buy put 0.0% below, X3 [F2 expiry within 2 trading days] | 48 | 27.1% | 9,307 | 7,745 | -2,611 | -4,935 | no |
| B | buy put 1.0% below, X3 [F3 previous VIX 18 or less] | 89 | 11.2% | 2,793 | 10,281 | -1,266 | -4,205 | no |

**Chosen on development:** buy put 0.5% below, X3 [F2 expiry within 2 trading days].

2025-26 (third look for bearish options):

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Pass |
|---|---|---|---|---|---|---|---|---|
| B | chosen setting | 71 | 9.9% | -40,808 | 7,540 | -1,462 | -4,566 | no |
| B | same, volatility x0.8 | 82 | 13.4% | 16,100 | 9,247 | -1,206 | -4,811 | no |
| B | same, volatility x1.2 | 63 | 7.9% | -75,542 | 5,333 | -1,762 | -4,865 | no |
| B | same, 2 points per fill | 70 | 8.6% | -51,235 | 7,752 | -1,527 | -4,631 | no |

## C. Bear put spread: development

Settings: 36. Passing development: **0**.

Most profitable settings (30+ trades, worst within Rs 5,000):

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Pass |
|---|---|---|---|---|---|---|---|---|
| C | bear put spread 0.0% below, 200 pts, X3 [F2 expiry within 2 trading days] | 68 | 35.3% | 55,579 | 6,872 | -2,485 | -4,380 | no |
| C | bear put spread 0.5% below, 200 pts, X3 [F2 expiry within 2 trading days] | 68 | 25.0% | 47,533 | 6,348 | -1,184 | -3,723 | no |
| C | bear put spread 0.5% below, 100 pts, X3 [F2 expiry within 2 trading days] | 68 | 25.0% | 31,496 | 4,270 | -806 | -1,662 | no |
| C | bear put spread 0.0% below, 200 pts, X3 [F1 every bearish call] | 98 | 33.7% | 30,949 | 6,707 | -2,929 | -4,668 | no |
| C | bear put spread 0.5% below, 200 pts, X3 [F3 previous VIX 18 or less] | 95 | 22.1% | 29,521 | 6,888 | -1,556 | -3,689 | no |
| C | bear put spread 0.0% below, 200 pts, X3 [F3 previous VIX 18 or less] | 95 | 33.7% | 28,764 | 6,659 | -2,926 | -4,668 | no |

**Chosen on development:** bear put spread 0.0% below, 200 pts, X3 [F2 expiry within 2 trading days].

2025-26 (third look for bearish options):

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Pass |
|---|---|---|---|---|---|---|---|---|
| C | chosen setting | 91 | 27.5% | -50,148 | 5,622 | -2,889 | -4,857 | no |
| C | same, volatility x0.8 | 91 | 27.5% | -16,036 | 6,039 | -2,530 | -4,725 | no |
| C | same, volatility x1.2 | 91 | 27.5% | -75,534 | 5,319 | -3,159 | -4,931 | no |
| C | same, 2 points per fill | 89 | 28.1% | -50,393 | 5,502 | -2,937 | -4,942 | no |

## Information only: every development-passing setting on 2025-26

| Setting | Dev trades | Dev won | Dev net | 2025-26 trades | 2025-26 won | 2025-26 net | Worst |
|---|---|---|---|---|---|---|---|
| bear call spread 1.5% above, 50 pts, E1 [F1] | 50 | 94% | 715 | 93 | 89.2% | -40 | -3,183 |
| bear call spread 0.75% above, 50 pts, E1 [F2] | 53 | 91% | 588 | 63 | 81.0% | -8,157 | -2,894 |
| bear call spread 0.5% above, 50 pts, E1 [F2] | 55 | 80% | 2,008 | 69 | 71.0% | -12,458 | -2,657 |
| bear call spread 0.75% above, 50 pts, E4 [F2] | 53 | 89% | 688 | 63 | 76.2% | -12,548 | -2,894 |
| bear call spread 0.5% above, 50 pts, E4 [F2] | 55 | 80% | 4,001 | 69 | 68.1% | -13,269 | -2,657 |

## Verdict, round 4 (1 Dec 2026)

- **The loss cap works:** no trade lost more than Rs 4,942 in any test (rounds 1-3 lost up to Rs 50,228).
- **But no bearish trade made money on 2025-26.** Bear call spreads: best break-even (Rs -40); buying puts and bear
  put spreads made money in 2022-24 (bearish days kept falling) and lost in 2025-26 (they mostly bounced back).
- Bearish loop total: rounds 1-4 plus the 7-round share loop. 2025-26 has now been looked at three times for
  bearish options. **Loop stopped:** another round would be fitting to 2025-26.
- **What the system does on a bearish day (code, 1 Dec):** the situation check shows the capped candidate
  `nifty_bear_call_spread_1_5pct_50` (status tested, worst Rs -3,250 by construction) as a PAPER entry for live
  evidence, and says the default action is to **stand aside**. The naked call card is **paused** (no loss cap,
  breaks the owner's Rs 5,000 bearish cap).
