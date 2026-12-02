# Round X1: intraday exits (development 2022-24)

Made by `tools/intraday_exit_test.py`; plan docs/CLIMATE_TEST_PLAN.md round X1. Setup R5: best 4 spreads (A, D, E, F), capital Rs 150,000. Real entries; real 1-minute NIFTY path (NIFTYBEES scaled); MODELLED intraday option prices.

- Trades 2022-24: 355; with minute data for every held day: 264 (the other 91 keep their real held result under every rule).

| Rule | Mode | Trades | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Acceptable |
|---|---|---|---|---|---|---|---|---|---|
| hold, no early take | base | 274 | 95.6% | 223,084 | **4.13%** | -15.7% | 4.9% | yes | yes |
| hold, no early take | stress | 274 | 95.6% | 223,084 | **4.13%** | -15.7% | 4.9% | yes | yes |
| hold, take 50% | base | 326 | 95.7% | 79,379 | **1.47%** | -48.1% | 26.5% | NO | no |
| hold, take 50% | stress | 301 | 95.7% | 56,235 | **1.04%** | -48.0% | 27.8% | NO | no |
| hold, take 65% | base | 317 | 95.6% | 118,080 | **2.19%** | -47.4% | 22.3% | yes | no |
| hold, take 65% | stress | 299 | 96.0% | 143,134 | **2.65%** | -17.3% | 9.9% | yes | yes |
| hold, take 80% | base | 306 | 95.4% | 147,700 | **2.74%** | -46.5% | 20.4% | yes | no |
| hold, take 80% | stress | 296 | 95.9% | 186,656 | **3.46%** | -16.6% | 8.5% | yes | yes |
| stop at 1 x credit, no early take | base | 302 | 57.9% | -5,112 | **-0.09%** | -35.2% | 30.3% | NO | no |
| stop at 1 x credit, no early take | stress | 337 | 23.7% | -805,162 | **-14.91%** | -53.2% | 744.3% | NO | no |
| stop at 1 x credit, take 50% | base | 337 | 61.4% | -43,390 | **-0.80%** | -20.0% | 45.2% | NO | no |
| stop at 1 x credit, take 50% | stress | 337 | 23.7% | -815,347 | **-15.10%** | -53.2% | 754.3% | NO | no |
| stop at 1 x credit, take 65% | base | 334 | 58.4% | -66,892 | **-1.24%** | -43.2% | 56.1% | NO | no |
| stop at 1 x credit, take 65% | stress | 337 | 23.7% | -812,582 | **-15.05%** | -53.2% | 751.6% | NO | no |
| stop at 1 x credit, take 80% | base | 330 | 57.6% | -49,381 | **-0.91%** | -42.5% | 46.5% | NO | no |
| stop at 1 x credit, take 80% | stress | 337 | 23.7% | -809,338 | **-14.99%** | -53.2% | 748.4% | NO | no |
| stop at 1.5 x credit, no early take | base | 296 | 62.8% | -22,643 | **-0.42%** | -45.9% | 39.7% | NO | no |
| stop at 1.5 x credit, no early take | stress | 337 | 29.7% | -715,114 | **-13.24%** | -49.3% | 657.7% | NO | no |
| stop at 1.5 x credit, take 50% | base | 336 | 65.8% | -73,307 | **-1.36%** | -27.0% | 64.9% | NO | no |
| stop at 1.5 x credit, take 50% | stress | 337 | 29.7% | -752,187 | **-13.93%** | -50.7% | 694.3% | NO | no |
| stop at 1.5 x credit, take 65% | base | 331 | 63.7% | -87,144 | **-1.61%** | -53.8% | 76.4% | NO | no |
| stop at 1.5 x credit, take 65% | stress | 337 | 29.7% | -742,374 | **-13.75%** | -50.3% | 684.6% | NO | no |
| stop at 1.5 x credit, take 80% | base | 326 | 62.3% | -76,180 | **-1.41%** | -53.1% | 68.6% | NO | no |
| stop at 1.5 x credit, take 80% | stress | 337 | 29.7% | -730,941 | **-13.54%** | -49.9% | 673.3% | NO | no |
| stop at 2 x credit, no early take | base | 292 | 69.5% | -1,741 | **-0.03%** | -45.9% | 37.4% | NO | no |
| stop at 2 x credit, no early take | stress | 325 | 38.5% | -583,432 | **-10.80%** | -47.4% | 470.5% | NO | no |
| stop at 2 x credit, take 50% | base | 333 | 72.1% | -51,030 | **-0.94%** | -28.6% | 62.0% | NO | no |
| stop at 2 x credit, take 50% | stress | 336 | 37.5% | -693,481 | **-12.84%** | -49.3% | 571.7% | NO | no |
| stop at 2 x credit, take 65% | base | 326 | 70.6% | -57,657 | **-1.07%** | -45.7% | 55.8% | NO | no |
| stop at 2 x credit, take 65% | stress | 335 | 37.6% | -666,951 | **-12.35%** | -48.7% | 546.6% | NO | no |
| stop at 2 x credit, take 80% | base | 318 | 70.1% | -28,642 | **-0.53%** | -46.1% | 44.7% | NO | no |
| stop at 2 x credit, take 80% | stress | 334 | 37.7% | -642,350 | **-11.90%** | -48.1% | 523.5% | NO | no |
| stop at 3 x credit, no early take | base | 286 | 78.3% | 71,979 | **1.33%** | -45.9% | 26.8% | NO | no |
| stop at 3 x credit, no early take | stress | 298 | 58.4% | -279,142 | **-5.17%** | -61.8% | 194.5% | NO | no |
| stop at 3 x credit, take 50% | base | 332 | 80.1% | 2,590 | **0.05%** | -27.5% | 32.3% | NO | no |
| stop at 3 x credit, take 50% | stress | 323 | 57.9% | -458,440 | **-8.49%** | -76.2% | 339.8% | NO | no |
| stop at 3 x credit, take 65% | base | 326 | 79.4% | 5,712 | **0.11%** | -45.7% | 35.0% | NO | no |
| stop at 3 x credit, take 65% | stress | 321 | 57.3% | -426,679 | **-7.90%** | -75.3% | 313.3% | NO | no |
| stop at 3 x credit, take 80% | base | 314 | 78.3% | 24,184 | **0.45%** | -46.1% | 32.6% | NO | no |
| stop at 3 x credit, take 80% | stress | 315 | 57.8% | -375,192 | **-6.95%** | -74.3% | 266.7% | NO | no |
| stop when NIFTY touches the strike, no early take | base | 285 | 85.6% | 56,471 | **1.05%** | -23.4% | 25.4% | yes | no |
| stop when NIFTY touches the strike, no early take | stress | 285 | 85.6% | -67,107 | **-1.24%** | -34.9% | 75.4% | NO | no |
| stop when NIFTY touches the strike, take 50% | base | 334 | 87.4% | -28,224 | **-0.52%** | -27.1% | 54.9% | NO | no |
| stop when NIFTY touches the strike, take 50% | stress | 311 | 85.2% | -235,577 | **-4.36%** | -53.3% | 183.0% | NO | no |
| stop when NIFTY touches the strike, take 65% | base | 326 | 86.8% | -22,811 | **-0.42%** | -37.0% | 37.9% | NO | no |
| stop when NIFTY touches the strike, take 65% | stress | 307 | 86.0% | -170,598 | **-3.16%** | -52.4% | 124.4% | NO | no |
| stop when NIFTY touches the strike, take 80% | base | 316 | 85.4% | -8,438 | **-0.16%** | -36.2% | 33.1% | NO | no |
| stop when NIFTY touches the strike, take 80% | stress | 305 | 85.9% | -129,320 | **-2.39%** | -47.5% | 95.9% | NO | no |
| stop 0.5% before the strike, no early take | base | 285 | 81.8% | 95,076 | **1.76%** | -17.7% | 18.3% | yes | no |
| stop 0.5% before the strike, no early take | stress | 285 | 81.4% | -55,226 | **-1.02%** | -34.5% | 72.8% | NO | no |
| stop 0.5% before the strike, take 50% | base | 334 | 84.4% | 6,101 | **0.11%** | -26.7% | 47.1% | NO | no |
| stop 0.5% before the strike, take 50% | stress | 311 | 81.4% | -214,486 | **-3.97%** | -39.7% | 157.2% | NO | no |
| stop 0.5% before the strike, take 65% | base | 327 | 83.5% | 22,413 | **0.42%** | -23.0% | 35.3% | NO | no |
| stop 0.5% before the strike, take 65% | stress | 307 | 82.1% | -152,680 | **-2.83%** | -37.7% | 108.0% | NO | no |
| stop 0.5% before the strike, take 80% | base | 316 | 82.3% | 39,884 | **0.74%** | -19.1% | 28.6% | NO | no |
| stop 0.5% before the strike, take 80% | stress | 307 | 82.1% | -112,283 | **-2.08%** | -36.4% | 88.6% | NO | no |

## Verdict (development)

- **No rule beats holding by 0.5 point a month in both modes with the limits kept** (baseline base 4.13%, stress 4.13%). No final test is needed.

(Re-run 2 Dec 2026 with exact exit charges per leg instead of a flat Rs 25 an order: the verdict is unchanged.)

## Is the modelled intraday price fair?

Checked on 677 held days (every second trade): the model's cost to close at 15:29 against the REAL close cost.
Model minus real: median Rs -49 (-3% of the credit), mean Rs -4; 80% of days within -36% / +24% of the credit.
So the model does not overstate the cost: stops do not fire too early because of it. It cannot see the jump in
option volatility inside a falling day, which would make real stops cost MORE, not less.

## Why intraday exits lose here

- Stops: most trades that go against us come back before expiry (R7 found 36 of 58 breached trades recover). A stop
  turns those small, temporary paper losses into real ones, and every exit pays slippage on 2-4 legs again.
- Early profit-taking frees capital, which is re-used at once on more trades. The extra trades fall in the same
  sharp-fall months, so the worst month gets far worse (to about -47%).
- No rule beat holding; the 2025-26 final test (and its NIFTYBEES download) is not needed.
