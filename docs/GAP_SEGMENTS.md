# Gaps by segment: where to patch (30 Nov 2026)

Asked by the owner. Figures come from saved 2022 and 2023 intraday trades (2 a day, Rs 60,000). Years already seen:
this shows where to work, it does not prove any fix. Charges and slippage are the test's estimates.

## A. From the 8% a month target to the result (average month, percentage points)
Target 8.0 = strategy shortfall + charges + slippage + result. Charges are about 53% and slippage about 47% of cost
(Rs 30,000 trade: charges about 0.114%, slippage 0.10% assumed at 0.05% a side). Rounded.

| Set | Before costs | Strategy shortfall | Lost to charges | Lost to slippage | Result |
|---|---|---|---|---|---|
| Big move | 2.1 | 5.9 | 0.8 | 0.7 | +0.6 |
| First 30-minute rise | 0.3 | 7.7 | 0.4 | 0.3 | -0.4 |
| 30-minute breakout | 3.1 | 4.9 | 2.1 | 1.8 | -0.8 |
| Large gap | 0.2 | 7.8 | 0.9 | 0.7 | -1.4 |
| Small gap | 3.6 | 4.4 | 2.0 | 1.8 | -0.2 |
| Gap down | 1.4 | 6.6 | 0.8 | 0.7 | -0.1 |
| Big move with the market | 1.4 | 6.6 | 0.3 | 0.2 | +0.9 |
| Big move, wait for the move | 1.6 | 6.4 | 0.4 | 0.4 | +0.7 |

## B. Estimate if brokerage were Rs 0 (NOT confirmed for the owner's plan; not a rerun)
Saving = Rs 10 brokerage a side plus 18% GST = about Rs 23.6 a trade, times trades a month.

| Set | Trades a month | Now | Estimate |
|---|---|---|---|
| Big move | 14.2 | +0.6 | about +1.2 |
| First 30-minute rise | 6.5 | -0.4 | about -0.1 |
| 30-minute breakout | 37.1 | -0.8 | about +0.7 |
| Large gap | 15.2 | -1.4 | about -0.8 |
| Small gap | 35.7 | -0.2 | about +1.2 |
| Gap down | 14.0 | -0.1 | about +0.5 |
| Big move with the market | 4.8 | +0.9 | about +1.1 |
| Big move, wait for the move | 7.8 | +0.7 | about +1.0 |

Earlier "failed" results stand. A confirmed charge may be added as a second cost scenario, with a written note first.

## C. Segments
| Segment | State | Can it be patched? |
|---|---|---|
| 1. Strategy | Largest gap: even before costs the best is 3.6 against 8. Without the best 5% of trades all eight checked lose. 48 + 28 changed versions failed | Needs new information (news, other holding period); not proven |
| 2. Charges | About half of the cost | Confirm Kotak brokerage |
| 3. Slippage | Assumed, never measured | Needs live buy and sell prices and practice trading |
| 4. Money | Percent return hardly changes with more money; bigger trades save about 0.04 to 0.06 points per trade if slippage is unchanged. F&O selling needs more than Rs 60,000 and its loss has no limit | Not the main gap now. Margin only under the owner's condition |
| 5. Data | Daily F&O prices only; no announcement source confirmed; order of prices inside a minute unknown (714 breakout trades); 16 stocks not found in the download; saved older minute prices are adjusted for later splits; swing test needs company records | Partly: free Kotak F&O check first |
| 6. Testing trust | Future-data check on 39 days, 149 old versions: no change found (limits in `FUTURE_DATA_CHECK_RESULT.md`) | Partly: other engines not checked |
| 7. Live operation | No live prices, no live practice trading, real orders off | Yes, after a price feed; orders last |

## Order of work
1. Confirm brokerage (free). 2. Finish the checker. 3. Kotak F&O data check. 4. Swing test inputs.
5. Announcement source. 6. Live prices and practice trading, which also measures slippage. 7. Money and margin last.
