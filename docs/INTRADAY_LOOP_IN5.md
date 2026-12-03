# Round IN5: days split by the in-day call, then situations

Plan: `docs/INTRADAY_LOOP_LOG.md` round IN5. Entry modelled at the call time, exit at the REAL close.

- Model check (development days, 1432 contracts): real close / modelled close, median **1.030** (median difference +0.56 points). Every modelled entry price is multiplied by it.

- Development 2023-04-11 - 2024: 248 call days (bullish 126, bearish 89, sideways 33).
- Cells tried: 1,260. Kept (15+ trades, 90%+ won, profit at base and stress): **8**.

| Situation | Shape | Trades | Won | Return on capital |
|---|---|---|---|---|
| bearish, expiry=expiry day | sold 0.25% from NIFTY, wing 100 | 17 | 94.1% | 15.99% |
| bearish, expiry=expiry day | sold 0.5 x VIX day move from NIFTY, wing 100 | 15 | 100.0% | 11.24% |
| bearish, expiry=expiry day | sold 0.25% from NIFTY, wing 200 | 17 | 94.1% | 10.82% |
| bullish, expiry=expiry day | sold 0.25% from NIFTY, wing 100 | 18 | 94.4% | 8.24% |
| bearish, expiry=expiry day | sold 0.5 x VIX day move from NIFTY, wing 200 | 16 | 100.0% | 6.92% |
| bearish, expiry=expiry day | sold 0.5% from NIFTY, wing 200 | 15 | 100.0% | 6.32% |
| bullish, expiry=expiry day | sold 0.25% from NIFTY, wing 200 | 18 | 94.4% | 6.00% |
| bullish, expiry=expiry day & vix=under 15 | sold 0.25% from NIFTY, wing 200 | 15 | 93.3% | 3.36% |

## Portfolio (morning budget = the business rule)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Pass |
|---|---|---|---|---|---|---|---|---|---|
| dev, day budget Rs 31,500 (stress 1.15%) | 89 | 4.2 | 95.5% | 71,577 | **2.27%** | -5.4% (2024-09) | 4.0% | yes | no |
| dev, day budget Rs 20,000 (stress 0.74%) | 72 | 3.4 | 95.8% | 49,506 | **1.57%** | -5.4% (2024-09) | 4.3% | yes | no |

**No setting passes on development. Final not run.**
