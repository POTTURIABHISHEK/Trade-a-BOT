# Long term loss study: where the best setting loses and misses

Made by `long_term/loss_study.py` on 2026-12-02 01:51. Rules: `LONG_TERM_FACTORS_PLAN.md` section 12. Setting studied: RAMOM top 10, each held 6 months, no target, no stop (the section 11 choice). Causes are found on development (2018-2022); fixes are chosen there and checked once on 2023-2026. **Research only, not advice.**

## Development 2018-2022: 100 trades, 55% won, ROI +24.8% a year, worst fall -34.7%

Average winning trade +35.0%, average losing trade -18.2%. Winners added +1928 trade-points, losers -820.

### 1. Why the losing trades lost

| Cause | Losing trades | Share of all loss | Average loss |
|---|---|---|---|
| Crash (-30% or worse) | 12 | 54% | -36.8% |
| Market fall (NIFTY -5% or worse in the hold) | 7 | 13% | -14.9% |
| Gave back a gain (was +15% or more) | 11 | 16% | -12.0% |
| Never worked (never +5%) | 8 | 10% | -10.4% |
| Other | 7 | 7% | -8.6% |

### 2. Gain given back

On average a trade was at +35.2% at its best and ended at +11.1%: +24.1% given back. Losing trades had been up +15.5% at their best (median +11.6%).

### 3. Entry facts against the result

| ext | Trades | Win rate | Average trade |
|---|---|---|---|
| up to 30% above 200-day avg | 35 | 63% | +10.7% |
| 30-60% above | 35 | 43% | +5.1% |
| 60-100% above | 22 | 59% | +13.1% |
| over 100% above | 8 | 62% | +33.1% |

| vol | Trades | Win rate | Average trade |
|---|---|---|---|
| swing under 30% | 16 | 56% | +4.1% |
| 30-40% | 20 | 45% | +0.8% |
| 40-50% | 25 | 56% | +9.2% |
| 50% or more | 39 | 59% | +20.4% |

| rank | Trades | Win rate | Average trade |
|---|---|---|---|
| rank 1-3 | 32 | 69% | +20.8% |
| rank 4-7 | 38 | 42% | +4.3% |
| rank 8+ (a slot was filled late) | 30 | 57% | +9.2% |

| nifty_3m | Trades | Win rate | Average trade |
|---|---|---|---|
| NIFTY down in the 3 months before | 28 | 57% | +2.9% |
| up 0-5% | 22 | 45% | -0.9% |
| up 5% or more | 50 | 58% | +20.9% |

| Bought in | Trades | Win rate | Average trade |
|---|---|---|---|
| 2017 | 10 | 30% | -3.9% |
| 2018 | 20 | 55% | -0.6% |
| 2019 | 20 | 55% | +5.0% |
| 2020 | 20 | 75% | +45.8% |
| 2021 | 20 | 45% | +2.5% |
| 2022 | 10 | 60% | +9.0% |

### 4. Missed winners

Where the 10 best shares of each next 6 months (traded value Rs 10 crore a day or more) stood when we picked:

| Where it stood | Count | Share |
|---|---|---|
| not in the top 300 traded or failed the data checks | 91 | 17% |
| ranked 11-30 | 50 | 9% |
| ranked 31-100 | 122 | 23% |
| ranked lower | 248 | 46% |
| in the top 10 | 29 | 5% |

How each part of the ranking did over the next 6 months (average of all month-ends):

| Part of the ranking | Share-months | Average 6-month change | Share that rose |
|---|---|---|---|
| Ranks 1-10 (bought) | 538 | +13.6% | 54% |
| Ranks 11-30 | 1,078 | +10.2% | 55% |
| Ranks 31-100 | 3,771 | +7.3% | 54% |
| The rest | 10,758 | +3.6% | 49% |

### 5. The worst trades

| Share | Bought | Sold | Result | Best on the way | Above 200-day avg at entry | Swing | NIFTY in the hold | Exit |
|---|---|---|---|---|---|---|---|---|
| HEG | 2018-12-31 | 2019-06-28 | -60.6% | +0.0% | +1.1% | 57% | +8.5% | longest hold |
| RAIN | 2017-12-29 | 2018-06-29 | -48.2% | +24.5% | +108.4% | 55% | +1.7% | longest hold |
| IEX | 2021-12-31 | 2022-06-30 | -37.6% | +5.6% | +45.0% | 46% | -9.1% | longest hold |
| AVANTIFEED | 2017-12-29 | 2018-06-29 | -36.7% | +6.3% | +42.8% | 47% | +1.7% | longest hold |
| CHENNPETRO | 2022-06-30 | 2022-12-30 | -34.5% | +0.3% | +90.5% | 59% | +14.7% | longest hold |
| FSL | 2018-06-29 | 2018-12-31 | -33.9% | +7.7% | +38.0% | 44% | +1.4% | longest hold |
| DBL | 2017-12-29 | 2018-06-29 | -33.3% | +21.7% | +65.8% | 43% | +1.7% | longest hold |
| AAVAS | 2019-12-31 | 2020-06-30 | -32.8% | +3.0% | +32.8% | 33% | -15.3% | longest hold |

## Final 2023-2026: 72 trades, 54% won, ROI +20.9% a year, worst fall -41.1%

Average winning trade +35.9%, average losing trade -15.5%. Winners added +1400 trade-points, losers -513.

### 1. Why the losing trades lost

| Cause | Losing trades | Share of all loss | Average loss |
|---|---|---|---|
| Crash (-30% or worse) | 4 | 25% | -32.6% |
| Market fall (NIFTY -5% or worse in the hold) | 7 | 18% | -13.4% |
| Gave back a gain (was +15% or more) | 4 | 8% | -10.7% |
| Never worked (never +5%) | 13 | 38% | -15.0% |
| Other | 5 | 10% | -10.1% |

### 2. Gain given back

On average a trade was at +29.7% at its best and ended at +12.3%: +17.4% given back. Losing trades had been up +8.1% at their best (median +4.0%).

### 3. Entry facts against the result

| ext | Trades | Win rate | Average trade |
|---|---|---|---|
| up to 30% above 200-day avg | 16 | 44% | +13.5% |
| 30-60% above | 35 | 49% | +4.8% |
| 60-100% above | 17 | 82% | +33.1% |
| over 100% above | 4 | 25% | -15.4% |

| vol | Trades | Win rate | Average trade |
|---|---|---|---|
| swing under 30% | 9 | 56% | +10.5% |
| 30-40% | 23 | 48% | +4.3% |
| 40-50% | 18 | 67% | +24.0% |
| 50% or more | 22 | 50% | +11.9% |

| rank | Trades | Win rate | Average trade |
|---|---|---|---|
| rank 1-3 | 22 | 55% | +16.4% |
| rank 4-7 | 29 | 66% | +13.0% |
| rank 8+ (a slot was filled late) | 21 | 38% | +7.1% |

| nifty_3m | Trades | Win rate | Average trade |
|---|---|---|---|
| NIFTY down in the 3 months before | 11 | 18% | -0.2% |
| up 0-5% | 1 | 100% | +23.2% |
| up 5% or more | 60 | 60% | +14.4% |

| Bought in | Trades | Win rate | Average trade |
|---|---|---|---|
| 2022 | 10 | 80% | +22.6% |
| 2023 | 20 | 90% | +33.3% |
| 2024 | 20 | 20% | -4.5% |
| 2025 | 20 | 35% | -1.5% |
| 2026 | 2 | 100% | +57.5% |

### 4. Missed winners

Where the 10 best shares of each next 6 months (traded value Rs 10 crore a day or more) stood when we picked:

| Where it stood | Count | Share |
|---|---|---|
| not in the top 300 traded or failed the data checks | 312 | 66% |
| ranked 11-30 | 20 | 4% |
| ranked 31-100 | 44 | 9% |
| ranked lower | 83 | 18% |
| in the top 10 | 11 | 2% |

How each part of the ranking did over the next 6 months (average of all month-ends):

| Part of the ranking | Share-months | Average 6-month change | Share that rose |
|---|---|---|---|
| Ranks 1-10 (bought) | 468 | +13.7% | 60% |
| Ranks 11-30 | 937 | +9.5% | 56% |
| Ranks 31-100 | 3,280 | +11.2% | 61% |
| The rest | 9,384 | +7.8% | 58% |

### 5. The worst trades

| Share | Bought | Sold | Result | Best on the way | Above 200-day avg at entry | Swing | NIFTY in the hold | Exit |
|---|---|---|---|---|---|---|---|---|
| ADANIENT | 2022-12-30 | 2023-06-30 | -38.5% | +0.0% | +33.7% | 37% | +6.0% | longest hold |
| COCHINSHIP | 2024-06-28 | 2024-12-31 | -31.0% | +29.3% | +132.5% | 64% | -1.5% | longest hold |
| SOLARINDS | 2025-06-30 | 2025-12-31 | -30.8% | +0.0% | +53.2% | 36% | +2.4% | longest hold |
| OFSS | 2024-12-31 | 2025-06-30 | -30.2% | +0.0% | +25.5% | 46% | +7.9% | longest hold |
| DEEPAKFERT | 2025-06-30 | 2025-12-31 | -25.1% | +2.1% | +39.7% | 51% | +2.4% | longest hold |
| PGEL | 2024-12-31 | 2025-06-30 | -23.5% | +4.4% | +111.1% | 55% | +7.9% | longest hold |
| CUPID | 2025-12-31 | 2026-03-09 | -22.8% | +1.3% | +181.6% | 45% | -8.0% | stopped or break |
| MUTHOOTFIN | 2025-12-31 | 2026-06-30 | -21.8% | +7.3% | +35.2% | 31% | -8.7% | longest hold |

## 6. Fixes for the causes, chosen on development

Tried: trailing stop from the trade's highest close (for gains given back and crashes), skipping shares too far above their 200-day average (late, stretched entries), skipping very jumpy shares, and no new buys when NIFTY is below its 200-day average (market falls). Chosen by ROI per unit of worst fall on development.

| Trailing stop | Max above 200-day avg | Max swing | Market filter | Win rate | ROI a year | Worst fall | Avg losing trade | ROI / worst fall |
|---|---|---|---|---|---|---|---|---|
| none | none | none | none | 55.0% | +24.8% | -34.7% | -18.2% | 0.71 | (no fix)
| 20.0% | 80.0% | 60.0% | nifty | 44.4% | +28.7% | -21.5% | -14.5% | 1.33 |
| 20.0% | 80.0% | 60.0% | none | 49.3% | +27.1% | -29.3% | -15.0% | 0.92 |
| 20.0% | 80.0% | none | nifty | 43.4% | +20.8% | -22.9% | -14.7% | 0.91 |
| 20.0% | none | 60.0% | none | 48.0% | +26.6% | -30.4% | -14.5% | 0.87 |
| none | none | 60.0% | none | 55.0% | +31.5% | -36.7% | -18.6% | 0.86 |
| 20.0% | 30.0% | 60.0% | nifty | 52.0% | +14.7% | -19.0% | -12.7% | 0.77 |
| 20.0% | none | 60.0% | nifty | 44.2% | +20.2% | -26.5% | -13.2% | 0.76 |
| 20.0% | 80.0% | none | none | 47.3% | +21.4% | -29.2% | -15.1% | 0.73 |
| 15.0% | none | 60.0% | none | 47.3% | +24.0% | -33.5% | -12.2% | 0.72 |
| none | none | none | none | 55.0% | +24.8% | -34.7% | -18.2% | 0.71 |
| 15.0% | 30.0% | 60.0% | none | 49.4% | +18.8% | -26.9% | -11.8% | 0.70 |
| 30.0% | 50.0% | 60.0% | nifty | 50.0% | +20.2% | -29.4% | -18.4% | 0.69 |
| 15.0% | 80.0% | none | none | 40.8% | +25.0% | -37.3% | -11.6% | 0.67 |
| 25.0% | 30.0% | 40.0% | none | 57.5% | +15.2% | -23.0% | -15.6% | 0.66 |
| 15.0% | 50.0% | 50.0% | nifty | 45.2% | +14.3% | -21.8% | -10.8% | 0.65 |

Top 15 of 160 shown.

## 7. The chosen fix, checked once on 2023-2026

| Version | Period | Win rate | ROI a year | Rs 100 became | Worst fall | Avg losing trade | Worst trade |
|---|---|---|---|---|---|---|---|
| No fix | 2018-2022 | 55.0% | +24.8% | Rs 308 | -34.7% | -18.2% | -60.6% |
| With fix | 2018-2022 | 44.4% | +28.7% | Rs 360 | -21.5% | -14.5% | -24.9% |
| No fix | 2023-2026 | 54.2% | +20.9% | Rs 213 | -41.1% | -15.5% | -38.5% |
| With fix | 2023-2026 | 46.6% | +14.8% | Rs 173 | -23.7% | -15.1% | -28.9% |

Chosen fix: trailing stop 20.0%, at most 80.0% above the 200-day average, swing at most 60.0%, market filter nifty.
