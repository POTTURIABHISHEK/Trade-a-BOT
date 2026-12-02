# Root cause of the low ROI (REAL prices, 2022 - Nov 2026, spreads, 1 lot per trade)

Made by `tools/roi_root_cause.py`. ROI a month = credit / capital per trade x share of credit kept x
how often capital is in use. Capital per trade = wing x 65 (the most it can lose).

## The whole tool

- 1239 trades, 96.8% won.
- Credit collected per trade = **3.54% of the capital it blocks** (average credit Rs 968 on Rs 27,364).
- Credit kept after losses: **61%**; losses eat 36% of the profit of the winners (average win Rs 943, average loss Rs 10,067: one loss = 11 wins).
- Capital in use: peak Rs 442,000, median Rs 175,500 (**40% of the peak**); days with nothing open: 0%.
- While open, capital earns 7.8% a month; on the peak it earns 2.7% a month.

## By trade

| trade | trades | won | credit / capital | credit kept | avg win | avg loss | losses eat | ROC a month while open | net |
|---|---|---|---|---|---|---|---|---|---|
| D | 72 | 95.8% | 3.44% | 58% | 870 | 7,521 | 38% | 22.2% | 37,493 |
| A | 316 | 94.9% | 6.78% | 57% | 2,171 | 15,914 | 39% | 10.9% | 396,657 |
| F | 56 | 98.2% | 1.35% | 85% | 266 | 2,057 | 14% | 10.1% | 12,549 |
| E | 131 | 96.9% | 2.32% | 77% | 576 | 3,068 | 17% | 7.6% | 60,941 |
| B | 399 | 98.2% | 1.66% | 61% | 431 | 9,037 | 37% | 7.3% | 105,708 |
| C | 83 | 91.6% | 4.34% | 52% | 1,152 | 5,526 | 44% | 6.6% | 48,841 |
| I | 75 | 97.3% | 2.45% | 71% | 593 | 4,613 | 21% | 3.8% | 34,079 |
| G | 86 | 100.0% | 1.14% | 100% | 296 | 0 | -0% | 2.2% | 25,436 |
| H | 21 | 100.0% | 1.12% | 100% | 292 | 0 | -0% | 2.1% | 6,141 |

## By VIX at entry

| VIX | trades | won | credit / capital | credit kept | avg win | avg loss | losses eat | ROC a month while open | net |
|---|---|---|---|---|---|---|---|---|---|
| <12 | 199 | 97.0% | 1.23% | 39% | 311 | 5,996 | 60% | 1.4% | 24,081 |
| 12-13 | 133 | 99.2% | 1.40% | 95% | 363 | 2,057 | 4% | 4.8% | 45,886 |
| 13-14 | 163 | 96.3% | 2.06% | 48% | 541 | 6,952 | 49% | 3.5% | 43,166 |
| 14-16 | 262 | 99.2% | 2.73% | 81% | 745 | 16,293 | 17% | 8.4% | 161,029 |
| 16-20 | 315 | 94.9% | 4.42% | 50% | 1,242 | 10,746 | 46% | 8.5% | 199,496 |
| 20+ | 167 | 94.6% | 8.42% | 63% | 2,358 | 13,157 | 32% | 21.4% | 254,187 |

## By year

| year | trades | won | credit / capital | credit kept | avg win | avg loss | losses eat | ROC a month while open | net |
|---|---|---|---|---|---|---|---|---|---|
| 2022 | 318 | 95.0% | 5.29% | 45% | 1,462 | 14,091 | 51% | 9.4% | 215,954 |
| 2023 | 175 | 97.1% | 1.30% | 42% | 333 | 6,360 | 56% | 1.6% | 24,886 |
| 2024 | 261 | 98.1% | 2.96% | 81% | 805 | 6,886 | 17% | 9.2% | 171,742 |
| 2025 | 243 | 98.4% | 2.68% | 88% | 717 | 4,336 | 10% | 9.0% | 154,062 |
| 2026 | 242 | 95.9% | 4.14% | 59% | 1,099 | 9,367 | 37% | 8.4% | 161,202 |

## The 5 worst months: which trades lost

- **2022-01: Rs -64,574**. Losing trades: 3 (A x3), lost Rs 76,245; they settled on 2022-01-27.
- **2026-03: Rs -25,983**. Losing trades: 5 (A x3, I x1, B x1), lost Rs 73,949; they settled on 2026-03-10, 2026-03-17, 2026-03-24, 2026-03-30.
- **2022-02: Rs -17,017**. Losing trades: 2 (A x1, B x1), lost Rs 55,096; they settled on 2022-02-24.
- **2023-07: Rs -14,695**. Losing trades: 2 (C x2), lost Rs 17,619; they settled on 2023-07-06, 2023-07-20.
- **2023-10: Rs -6,671**. Losing trades: 2 (I x1, B x1), lost Rs 8,603; they settled on 2023-10-26.

## Losses settle together (same expiry)

- 40 losing trades settled on 29 expiry days; the 8 worst expiry days:
  - 2022-01-27: 3 losing trades, Rs -76,245
  - 2022-02-24: 2 losing trades, Rs -55,096
  - 2026-03-30: 2 losing trades, Rs -35,821
  - 2022-06-16: 1 losing trades, Rs -29,604
  - 2026-03-10: 1 losing trades, Rs -27,010
  - 2024-12-26: 2 losing trades, Rs -23,214
  - 2022-07-21: 3 losing trades, Rs -21,272
  - 2022-03-03: 3 losing trades, Rs -19,139

## Costs and the R4 fix attempt (2 Dec 2026)

- Entry slippage (1 point per leg) and charges take **14% of the gross credit** (Rs 163 of Rs 1,132 per trade).
- R4 (docs/ROI_LOOP_RESULT.md): narrower wings on the same sold strikes raised credit / capital only a little
  (trade A 6.9% -> 8.8% at a 200 wing) because the bought option is not worthless; 2-point slippage then made
  most narrow wings lose (B, F, G, H, I). Chosen setting: 2.66% a month in 2022-24, 2.77% in 2025-26 with a -60.8%
  month. Worse than R1-R3. VIX filter (skip under 12) and the same-expiry limit lowered ROI too.

## Conclusion

The ROI is low because of the TRADE TYPE, not a fault in the tool: far out-of-the-money spreads held to expiry earn
about 3.5% of the capital they block per trade, losses take a third of that (one loss = 11 wins) and costs take
14% of the premium. That is what buys the 96% win rate. With 1 lot per trade and the Rs 31,500 cap the ceiling is
about 4-5% a month; every lever tried (capital size, order, early profit, stops, wings, VIX filter, expiry limit)
moves it within 2.5-5%.
