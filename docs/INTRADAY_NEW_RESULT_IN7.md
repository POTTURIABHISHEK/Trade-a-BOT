# Intraday round IN7: BANKNIFTY options (the gap left in the data)

Plan: `docs/INTRADAY_LOOP_LOG.md`, part 3. Sell a spread at the open, out at the real close (expiry day:
settled at the index close). Lot 30, strike step 100, wing 200 / 400, 1 / 2 points a leg (base / stress).

Index check: BANK_SECTOR close vs the options file's underlying on 590 days: median gap 0.000%, largest 0.00%.
BANKNIFTY trades tried: 36,070 (1073 days; find years 360 days, of which expiry days 76).
Cells tried (NIFTY + BANKNIFTY): 21,913. Kept: NIFTY 7, BANKNIFTY **48**.

## BANKNIFTY: closest to the 90% rule (profitable cells, find years)

| Shape | Situation | Trades | Won | Net Rs | Return on capital Jul 2022-24 |
|---|---|---|---|---|---|
| BANKNIFTY put spread 1% out, wing 400 | expiry=expiry day & call wall=2%+ | 25 | 100.0% | 20,185 | 5.55% |
| BANKNIFTY condor spread 1% out, wing 200 | expiry=expiry day & pcr=0.8-1.2 | 20 | 100.0% | 19,783 | 14.64% |
| BANKNIFTY put spread 1% out, wing 400 | vix=15-20 & expiry=expiry day | 25 | 100.0% | 19,524 | 7.48% |
| BANKNIFTY put spread 1.5% out, wing 400 | expiry=expiry day | 48 | 100.0% | 15,650 | 3.17% |
| BANKNIFTY put spread 1% out, wing 200 | vix=15-20 & expiry=expiry day | 24 | 100.0% | 12,727 | 10.21% |

## Kept BANKNIFTY cells

| Shape | Situation | Trades Jul 2022-24 | Won | Return on capital |
|---|---|---|---|---|
| BANKNIFTY condor spread 1% out, wing 200 | trend=above 20-day & expiry=expiry day | 49 | 95.9% | 12.06% |
| BANKNIFTY put spread 1% out, wing 200 | vix=15-20 & expiry=expiry day | 34 | 100.0% | 10.21% |
| BANKNIFTY put spread 1% out, wing 200 | expiry=expiry day & put wall=2%+ | 47 | 95.7% | 8.57% |
| BANKNIFTY put spread 1% out, wing 400 | vix=15-20 & expiry=expiry day | 35 | 100.0% | 7.48% |
| BANKNIFTY put spread 1% out, wing 200 | expiry=expiry day & call wall=2%+ | 57 | 96.5% | 7.27% |
| BANKNIFTY call spread 0.5% out, wing 200 | vix=12-15 & expiry=expiry day | 54 | 90.7% | 6.98% |
| BANKNIFTY OI wall: put spread at the wall, wing 400 | expiry=expiry day & call wall=2%+ | 32 | 93.8% | 6.80% |
| BANKNIFTY OI wall: put spread at the wall, wing 200 | expiry=expiry day & pcr=0.8-1.2 | 33 | 93.9% | 6.66% |
| BANKNIFTY condor spread 1% out, wing 400 | trend=above 20-day & expiry=expiry day | 64 | 92.2% | 6.02% |
| BANKNIFTY OI wall: put spread at the wall + 100, wing 200 | expiry=expiry day & pcr=0.8-1.2 | 33 | 97.0% | 5.79% |
| BANKNIFTY put spread 1% out, wing 200 | expiry=expiry day & pcr=0.8-1.2 | 39 | 94.9% | 5.69% |
| BANKNIFTY put spread 1% out, wing 400 | expiry=expiry day & call wall=2%+ | 58 | 96.6% | 5.55% |
| BANKNIFTY put spread 1% out, wing 200 | trend=above 20-day & expiry=expiry day | 60 | 96.7% | 5.35% |
| BANKNIFTY call spread 0.5% out, wing 400 | vix=12-15 & expiry=expiry day | 54 | 90.7% | 5.23% |
| BANKNIFTY put spread 1% out, wing 200 | expiry=expiry day | 103 | 95.1% | 5.21% |
| BANKNIFTY put spread 1% out, wing 200 | trend=below 20-day & expiry=expiry day | 43 | 93.0% | 5.02% |
| BANKNIFTY put spread 1% out, wing 400 | expiry=expiry day & put wall=2%+ | 51 | 94.1% | 4.88% |
| BANKNIFTY condor spread 1.5% out, wing 400 | expiry=expiry day | 57 | 93.0% | 4.76% |
| BANKNIFTY OI wall: put spread at the wall, wing 400 | expiry=expiry day & pcr=0.8-1.2 | 36 | 94.4% | 4.65% |
| BANKNIFTY put spread 1% out, wing 200 | prev move=down & expiry=expiry day | 40 | 95.0% | 4.61% |
| BANKNIFTY put spread 1.5% out, wing 200 | expiry=expiry day | 67 | 98.5% | 4.45% |
| BANKNIFTY OI wall: put spread at the wall + 100, wing 200 | prev move=up & expiry=expiry day | 31 | 96.8% | 4.42% |
| BANKNIFTY OI wall: put spread at the wall + 100, wing 400 | expiry=expiry day & pcr=0.8-1.2 | 33 | 97.0% | 4.35% |
| BANKNIFTY put spread 1% out, wing 200 | expiry=expiry day & pcr=under 0.8 | 46 | 93.5% | 4.25% |
| BANKNIFTY put spread 1.5% out, wing 400 | expiry=expiry day & call wall=2%+ | 51 | 98.0% | 4.14% |

## Portfolios Jul 2022-24 (Rs 1.5 lakh; one Rs 31,500 morning budget across both indices)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Pass |
|---|---|---|---|---|---|---|---|---|---|
| NIFTY cells only (IN6) (stress 1.77%) | 252 | 8.4 | 95.2% | 112,347 | **2.50%** | -2.4% (2024-07) | 1.6% | yes | no |
| NIFTY + BANKNIFTY as traded then (weekly BANKNIFTY; information only) (stress 4.66%) | 605 | 20.2 | 93.9% | 263,861 | **5.86%** | -3.4% (2023-06) | 3.3% | yes |
| NIFTY + BANKNIFTY on TODAY's calendar (monthly BANKNIFTY) (stress 2.03%) | 312 | 10.4 | 95.2% | 127,462 | **2.83%** | -7.6% (2023-07) | 5.7% | NO | no |

No today's-calendar portfolio passes every mark on Jul 2022-24. Final not run.

## Why the ROI is capped

Expiry mornings a month, Jul 2022-24: NIFTY 4.2, BANKNIFTY 4.1 (BANKNIFTY weekly until Nov 2024; today monthly, on a NIFTY expiry day). F&O's 5.56% a month = Rs 8,340 a month; with about 4.3 expiry mornings that is Rs 1,940 a morning on at most Rs 31,500 at risk (6.2% of the risk, every morning, at 90%+ won).
