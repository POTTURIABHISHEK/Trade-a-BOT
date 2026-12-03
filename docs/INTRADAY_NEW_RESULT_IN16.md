# Intraday round IN16: wait for the direction on fingerprint stocks (shares, real 15-minute bars)

Plan: docs/INTRADAY_LOOP_LOG.md part 8, round IN16 (written before this result). Information only: the 90%-won rule is unchanged; the marks are the IN15 proposal (60%+ won and profit at stress, find Jul 2022-23 AND 2024).

Shapes: 192; cells with 60+ find trades: 1,176. **Kept: 0.** Shuffled situations: [0, 1, 0] kept by chance.

## Every day (no situation), best 15 by profit a trade

| Trade | Situation | Find trades | Won | Avg win | Avg loss | Rs a trade (stress) | 2024 trades | Won | Rs a trade (stress) |
|---|---|---|---|---|---|---|---|---|---|
| D2 fingerprint 4+ / strong at 10:45 short / stop low-high so far / target close | every day | 392 | 48.2% | 2,017 | 1,506 | 43 | 228 | 39.0% | -560 |
| D2 fingerprint 4+ / strong at 10:15 short / stop low-high so far / target close | every day | 403 | 49.6% | 2,001 | 1,723 | -25 | 222 | 41.4% | -435 |
| D1 fingerprint 4+ / 2-bar range break short / stop middle / target close | every day | 725 | 44.3% | 2,085 | 1,528 | -78 | 426 | 43.7% | -216 |
| D2 fingerprint 3+ / strong at 10:45 short / stop low-high so far / target close | every day | 786 | 48.5% | 1,759 | 1,545 | -94 | 514 | 45.1% | -350 |
| D2 fingerprint 4+ / strong at 10:45 short / stop low-high so far / target 2.0% | every day | 392 | 49.7% | 1,633 | 1,522 | -103 | 228 | 39.5% | -620 |
| D2 fingerprint 4+ / strong at 10:15 short / stop low-high so far / target 2.0% | every day | 403 | 51.1% | 1,723 | 1,705 | -103 | 222 | 42.8% | -497 |
| D1 fingerprint 4+ / 4-bar range break short / stop middle / target close | every day | 573 | 44.9% | 1,940 | 1,501 | -108 | 312 | 48.4% | -36 |
| D1 fingerprint 3+ / 2-bar range break short / stop middle / target close | every day | 1425 | 44.0% | 1,949 | 1,487 | -126 | 1006 | 44.2% | -210 |
| D1 fingerprint 3+ / 4-bar range break short / stop middle / target close | every day | 1129 | 44.7% | 1,819 | 1,431 | -127 | 768 | 47.0% | -131 |
| D1 fingerprint 4+ / 6-bar range break short / stop middle / target close | every day | 471 | 42.5% | 1,994 | 1,452 | -139 | 255 | 48.6% | -92 |
| D1 fingerprint 4+ / 4-bar range break short / stop middle / target 2.0% | every day | 573 | 48.3% | 1,617 | 1,495 | -141 | 312 | 50.0% | -91 |
| D1 fingerprint 3+ / 4-bar range break short / stop middle / target 2.0% | every day | 1129 | 47.7% | 1,575 | 1,425 | -143 | 768 | 48.4% | -185 |
| D2 fingerprint 2+ / strong at 10:45 short / stop low-high so far / target close | every day | 1681 | 49.3% | 1,538 | 1,486 | -147 | 1131 | 46.1% | -315 |
| D2 fingerprint 4+ / strong at 10:45 short / stop low-high so far / target 1.5% | every day | 392 | 51.3% | 1,462 | 1,532 | -147 | 228 | 40.4% | -618 |
| D1 fingerprint 3+ / 6-bar range break short / stop middle / target close | every day | 940 | 43.4% | 1,835 | 1,402 | -147 | 597 | 47.2% | -178 |

## Highest find win rates, best 15

| Trade | Situation | Find trades | Won | Avg win | Avg loss | Rs a trade (stress) | 2024 trades | Won | Rs a trade (stress) |
|---|---|---|---|---|---|---|---|---|---|
| D1 fingerprint 4+ / 2-bar range break buy / stop middle / target 1.0% | NIFTY SIDEWAYS | 83 | 67.5% | 1,136 | 2,003 | -35 | 57 | 49.1% | -722 |
| D1 fingerprint 3+ / 6-bar range break short / stop middle / target 1.0% | NIFTY DOWN | 224 | 64.3% | 1,157 | 1,456 | 74 | 94 | 51.1% | -478 |
| D1 fingerprint 4+ / 2-bar range break buy / stop middle / target 1.0% | market so far up | 74 | 63.5% | 1,165 | 1,763 | -54 | 100 | 63.0% | -168 |
| D2 fingerprint 3+ / strong at 10:45 short / stop low-high so far / target 1.0% | NIFTY DOWN | 153 | 63.4% | 1,176 | 1,826 | -73 | 85 | 48.2% | -632 |
| D2 fingerprint 4+ / strong at 10:15 short / stop low-high so far / target 1.0% | NIFTY DOWN | 64 | 62.5% | 1,155 | 1,901 | -141 | 41 | 46.3% | -658 |
| D1 fingerprint 3+ / 2-bar range break buy / stop middle / target 1.0% | market so far up | 178 | 61.8% | 1,171 | 1,614 | -43 | 281 | 64.4% | -162 |
| D2 fingerprint 3+ / strong at 10:15 short / stop low-high so far / target 1.0% | NIFTY DOWN | 170 | 61.8% | 1,187 | 1,873 | -133 | 98 | 48.0% | -610 |
| D1 fingerprint 3+ / 4-bar range break short / stop middle / target 1.0% | NIFTY DOWN | 274 | 61.7% | 1,179 | 1,563 | -22 | 132 | 48.5% | -483 |
| D2 fingerprint 3+ / strong at 10:45 short / stop low-high so far / target 1.0% | market so far up | 60 | 61.7% | 1,094 | 1,221 | 57 | 69 | 44.9% | -788 |
| D1 fingerprint 3+ / 2-bar range break short / stop middle / target 1.0% | NIFTY DOWN | 349 | 61.6% | 1,179 | 1,667 | -64 | 189 | 49.7% | -470 |
| D1 fingerprint 4+ / 2-bar range break short / stop middle / target 1.0% | NIFTY DOWN | 140 | 61.4% | 1,134 | 1,866 | -173 | 71 | 52.1% | -430 |
| D1 fingerprint 4+ / 4-bar range break short / stop middle / target 1.0% | NIFTY DOWN | 104 | 60.6% | 1,155 | 1,704 | -122 | 43 | 53.5% | -330 |
| D2 fingerprint 2+ / strong at 10:45 short / stop low-high so far / target 1.0% | NIFTY SIDEWAYS | 251 | 60.6% | 1,047 | 1,431 | -80 | 189 | 56.6% | -198 |
| D1 fingerprint 4+ / 2-bar range break short / stop other side / target 1.0% | NIFTY DOWN | 90 | 60.0% | 1,087 | 1,827 | -229 | 33 | 48.5% | -571 |
| D2 fingerprint 2+ / strong at 10:45 short / stop low-high so far / target 1.0% | market so far up | 148 | 59.5% | 978 | 1,375 | -126 | 145 | 49.7% | -505 |

Cells with profit at stress in both periods (30+ trades in 2024), any win rate: 7 of 1176.

### Those cells

| Trade | Situation | Find trades | Won | Avg win | Avg loss | Rs a trade (stress) | 2024 trades | Won | Rs a trade (stress) |
|---|---|---|---|---|---|---|---|---|---|
| D1 fingerprint 3+ / 2-bar range break buy / stop other side / target close | market so far up | 97 | 50.5% | 1,808 | 1,352 | 94 | 148 | 56.1% | 338 |
| D1 fingerprint 3+ / 2-bar range break buy / stop middle / target close | market so far up | 178 | 48.9% | 2,280 | 1,670 | 110 | 281 | 52.3% | 189 |
| D1 fingerprint 4+ / 2-bar range break buy / stop middle / target 2.0% | market so far up | 74 | 51.4% | 2,065 | 1,798 | 35 | 100 | 55.0% | 121 |
| D1 fingerprint 2+ / 2-bar range break buy / stop middle / target close | market so far up | 482 | 49.2% | 2,033 | 1,532 | 71 | 643 | 48.8% | 107 |
| D2 fingerprint 3+ / strong at 10:45 buy / stop low-high so far / target close | market so far up | 78 | 48.7% | 2,313 | 1,648 | 132 | 66 | 51.5% | 101 |
| D1 fingerprint 3+ / 2-bar range break buy / stop middle / target 2.0% | market so far up | 178 | 52.8% | 1,900 | 1,660 | 70 | 281 | 54.8% | 31 |
| D1 fingerprint 4+ / 4-bar range break short / stop middle / target close | market so far down | 206 | 46.1% | 2,458 | 1,650 | 95 | 147 | 46.3% | 23 |

