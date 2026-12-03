# Intraday loop: result

Plan: `docs/INTRADAY_LOOP_PLAN.md`; rounds: `docs/INTRADAY_LOOP_LOG.md`. Rs 1.5 lakh; real daily open / high / low / close; worse case when a stop and a target could both fire.

## Round IN1: NIFTY options in-day

- Cells tried: 37,179 (153 situations x 243 shapes). Kept on 2022-23 and confirmed on 2024: **92**.

Best kept cells by 2022-24 return on capital:

| Situation | Shape | Trades 2022-24 | Won | Return on capital |
|---|---|---|---|---|
| prev move=down & to expiry=expiry day | call spread 1% out, wing 100, no stop | 33 | 100.0% | 15.87% |
| prev move=down & to expiry=expiry day | call spread 1% out, wing 100, stop 3x | 33 | 97.0% | 14.98% |
| trend=below 20-day & to expiry=expiry day | call spread 1% out, wing 100, no stop | 39 | 100.0% | 12.57% |
| trend=below 20-day & to expiry=expiry day | call spread 0.75% out, wing 100, no stop | 48 | 100.0% | 10.11% |
| prev move=down & to expiry=expiry day | call spread 0.75% out, wing 100, stop 3x | 46 | 95.7% | 9.20% |
| prev move=down & to expiry=expiry day | call spread 0.75% out, wing 100, no stop | 46 | 95.7% | 8.55% |
| to expiry=expiry day | condor spread 1% out, wing 100, no stop | 58 | 91.4% | 7.76% |
| to expiry=expiry day | call spread 1% out, wing 100, no stop | 76 | 97.4% | 7.31% |
| prev move=down & to expiry=expiry day | call spread 1% out, wing 200, no stop | 37 | 97.3% | 6.37% |
| prev move=down & to expiry=expiry day | call spread 1% out, wing 200, stop 3x | 37 | 94.6% | 6.18% |
| vix=15-20 & to expiry=expiry day | call spread 0.75% out, wing 100, stop 3x | 43 | 95.3% | 5.83% |
| trend=below 20-day & to expiry=expiry day | call spread 1% out, wing 200, no stop | 45 | 100.0% | 5.48% |
| vix=15-20 & to expiry=expiry day | call spread 0.75% out, wing 100, no stop | 43 | 97.7% | 5.44% |
| trend=above 20-day & to expiry=expiry day | put spread 1% out, wing 100, no stop | 53 | 100.0% | 4.77% |
| prev move=down & to expiry=expiry day | call spread 1% out, wing 300, no stop | 39 | 97.4% | 4.72% |
| prev move=down & to expiry=expiry day | call spread 1% out, wing 300, stop 3x | 39 | 94.9% | 4.60% |
| prev move=down & to expiry=expiry day | call spread 0.75% out, wing 200, stop 3x | 53 | 94.3% | 4.42% |
| vix=15-20 & to expiry=expiry day | condor spread 1.0 x VIX day move out, wing 300, no stop | 34 | 97.1% | 4.32% |
| to expiry=expiry day | call spread 0.75% out, wing 100, no stop | 114 | 94.7% | 4.31% |
| trend=below 20-day & to expiry=expiry day | call spread 1% out, wing 300, no stop | 47 | 100.0% | 4.17% |
| vix=15-20 & to expiry=expiry day | call spread 0.75% out, wing 200, stop 3x | 46 | 93.5% | 3.79% |
| vix=15-20 & to expiry=expiry day | put spread 1.0 x VIX day move out, wing 100, no stop | 38 | 100.0% | 3.78% |
| trend=below 20-day & to expiry=expiry day | call spread 0.75% out, wing 200, no stop | 55 | 98.2% | 3.76% |
| vix=15-20 & to expiry=expiry day | call spread 0.75% out, wing 200, no stop | 46 | 97.8% | 3.75% |
| prev move=down & to expiry=expiry day | call spread 0.75% out, wing 300, stop 3x | 54 | 92.6% | 3.75% |

### Portfolio 2022-24 (all kept cells, best return on capital first)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Pass |
|---|---|---|---|---|---|---|---|---|---|
| all kept, base | 1699 | 47.2 | 95.1% | 595,684 | **11.03%** | -24.1% (2024-05) | 7.4% | yes |
| all kept, stress | 1237 | 34.4 | 96.4% | 529,182 | **9.80%** | -23.7% (2022-06) | 7.9% | yes |

## Round IN4: portfolio settings (2022-24)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Pass |
|---|---|---|---|---|---|---|---|---|---|
| any side, no day cap, all cells, day budget Rs 31,500 (stress 4.29%, worst -4.8%) | 559 | 15.5 | 94.8% | 251,026 | **4.65%** | -6.6% (2024-05) | 4.3% | yes | no |
| any side, no day cap, best 20 cells, day budget Rs 31,500 (stress 4.03%, worst -5.1%) | 429 | 11.9 | 95.6% | 245,170 | **4.54%** | -6.8% (2024-05) | 3.4% | yes | no |
| any side, no day cap, best 40 cells, day budget Rs 31,500 (stress 4.41%, worst -4.8%) | 496 | 13.8 | 95.4% | 251,010 | **4.65%** | -6.8% (2024-05) | 3.7% | yes | no |
| 1 per side, no day cap, all cells, day budget Rs 31,500 (stress 0.56%, worst -4.8%) | 265 | 7.4 | 94.7% | 49,668 | **0.92%** | -4.4% (2022-06) | 3.9% | yes | no |
| 1 per side, no day cap, best 20 cells, day budget Rs 31,500 (stress 0.74%, worst -3.5%) | 165 | 4.6 | 96.4% | 47,677 | **0.88%** | -3.1% (2024-05) | 4.4% | yes | no |
| 1 per side, no day cap, best 40 cells, day budget Rs 31,500 (stress 0.90%, worst -4.7%) | 227 | 6.3 | 95.6% | 56,636 | **1.05%** | -4.4% (2022-06) | 3.9% | yes | no |
| any side, no day cap, all cells, day budget Rs 20,000 (stress 3.48%, worst -7.9%) | 409 | 11.4 | 95.6% | 218,852 | **4.05%** | -5.4% (2024-05) | 3.3% | yes | no |
| any side, no day cap, best 20 cells, day budget Rs 20,000 (stress 3.44%, worst -4.0%) | 328 | 9.1 | 96.0% | 208,605 | **3.86%** | -5.7% (2024-05) | 3.4% | yes | no |
| any side, no day cap, best 40 cells, day budget Rs 20,000 (stress 3.49%, worst -7.9%) | 366 | 10.2 | 95.4% | 213,115 | **3.95%** | -5.4% (2024-05) | 3.6% | yes | no |
| 1 per side, no day cap, all cells, day budget Rs 20,000 (stress 0.50%, worst -4.8%) | 257 | 7.1 | 94.2% | 49,495 | **0.92%** | -4.4% (2022-06) | 3.9% | yes | no |
| 1 per side, no day cap, best 20 cells, day budget Rs 20,000 (stress 0.74%, worst -3.5%) | 165 | 4.6 | 96.4% | 47,677 | **0.88%** | -3.1% (2024-05) | 4.4% | yes | no |
| 1 per side, no day cap, best 40 cells, day budget Rs 20,000 (stress 0.87%, worst -4.7%) | 222 | 6.2 | 95.5% | 56,194 | **1.04%** | -4.4% (2022-06) | 3.9% | yes | no |
| any side, no day cap, all cells, day budget Rs 10,000 (stress 2.61%, worst -5.4%) | 158 | 4.4 | 96.2% | 145,499 | **2.69%** | -3.2% (2024-05) | 2.9% | yes | no |
| any side, no day cap, best 20 cells, day budget Rs 10,000 (stress 2.62%, worst -1.9%) | 145 | 4.0 | 96.6% | 144,722 | **2.68%** | -3.2% (2024-05) | 2.9% | yes | no |
| any side, no day cap, best 40 cells, day budget Rs 10,000 (stress 2.54%, worst -5.4%) | 153 | 4.2 | 96.1% | 144,356 | **2.67%** | -3.2% (2024-05) | 2.9% | yes | no |
| 1 per side, no day cap, all cells, day budget Rs 10,000 (stress 0.82%, worst -5.4%) | 144 | 4.0 | 95.8% | 46,827 | **0.87%** | -3.2% (2024-05) | 4.4% | yes | no |
| 1 per side, no day cap, best 20 cells, day budget Rs 10,000 (stress 0.79%, worst -1.9%) | 130 | 3.6 | 96.2% | 41,772 | **0.77%** | -3.2% (2024-05) | 4.5% | yes | no |
| 1 per side, no day cap, best 40 cells, day budget Rs 10,000 (stress 0.78%, worst -5.4%) | 139 | 3.9 | 95.7% | 45,684 | **0.85%** | -3.2% (2024-05) | 4.4% | yes | no |

### IN2 verdict

No setting passes every mark on 2022-24. Final not run.
