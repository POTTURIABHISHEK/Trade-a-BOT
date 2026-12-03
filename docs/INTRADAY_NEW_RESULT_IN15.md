# Intraday round IN15: follow the big movers (shares, real 15-minute bars)

Plan: docs/INTRADAY_LOOP_LOG.md part 7, round IN15 (written before this result). Information only: the owner's 90%-won rule is unchanged; the 60%-won mark is a proposal.

Big mover day: from the 9:30 open the stock later goes 3%+ up (or down). Find years: 69,866 stock-days, 7.7% big up, 6.6% big down. 2024: 9.8% up, 9.2% down.

## A. The big movers' fingerprint (find years; lift = how many times more often than on an average day)

### Before big UP moves (top 12 facts)

| Fact | Bucket | Stock-days | Big-move rate | Lift |
|---|---|---|---|---|
| today's gap | under -2% | 904 | 19.1% | 2.48 |
| first bar volume vs 20-day | 3x+ | 3,682 | 18.7% | 2.42 |
| today's gap | +2%+ | 1,341 | 17.7% | 2.30 |
| yesterday's move | +3%+ | 4,937 | 17.2% | 2.23 |
| yesterday's move | under -3% | 3,091 | 16.3% | 2.11 |
| yesterday's range vs 20-day | 2x+ | 3,577 | 16.0% | 2.07 |
| yesterday's volume vs 20-day | 2x+ | 6,015 | 13.8% | 1.79 |
| first bar volume vs 20-day | 2-3x | 3,439 | 12.8% | 1.66 |
| yesterday vs 20-day high / low | closed above 20-day high | 5,566 | 10.7% | 1.39 |
| today's gap | -2 to -0.5% | 5,772 | 9.9% | 1.28 |
| today's gap | +0.5 to 2% | 18,751 | 9.8% | 1.27 |
| yesterday's range vs 20-day | 1.3-2x | 10,886 | 9.7% | 1.25 |

Fingerprint (UP): yesterday's move = under -3%; yesterday's move = +3%+; yesterday's volume vs 20-day = 2x+; yesterday's range vs 20-day = 2x+; today's gap = under -2%; today's gap = +2%+; first bar volume vs 20-day = 2-3x; first bar volume vs 20-day = 3x+

| Score | Find stock-days | Find big-move rate | Find lift | 2024 stock-days | 2024 rate | 2024 lift |
|---|---|---|---|---|---|---|
| 1+ | 16,048 | 13.9% | 1.80 | 13,124 | 17.1% | 1.75 |
| 2+ | 6,590 | 17.4% | 2.25 | 5,369 | 21.8% | 2.24 |
| 3+ | 2,966 | 19.9% | 2.57 | 2,167 | 25.3% | 2.59 |
| 4+ | 1,220 | 23.3% | 3.01 | 818 | 30.1% | 3.08 |
| 5+ | 162 | 30.9% | 3.99 | 141 | 44.0% | 4.51 |

### Before big DOWN moves (top 12 facts)

| Fact | Bucket | Stock-days | Big-move rate | Lift |
|---|---|---|---|---|
| today's gap | +2%+ | 1,341 | 19.4% | 2.95 |
| yesterday's move | under -3% | 3,091 | 17.8% | 2.71 |
| yesterday's range vs 20-day | 2x+ | 3,577 | 16.0% | 2.44 |
| first bar volume vs 20-day | 3x+ | 3,682 | 15.6% | 2.38 |
| yesterday's move | +3%+ | 4,937 | 15.2% | 2.31 |
| yesterday's volume vs 20-day | 2x+ | 6,015 | 12.6% | 1.92 |
| today's gap | under -2% | 904 | 11.6% | 1.77 |
| yesterday vs 20-day high / low | closed below 20-day low | 2,842 | 10.7% | 1.63 |
| yesterday vs 20-day high / low | closed above 20-day high | 5,566 | 10.6% | 1.62 |
| first bar volume vs 20-day | 2-3x | 3,439 | 10.3% | 1.57 |
| yesterday's range vs 20-day | 1.3-2x | 10,886 | 9.0% | 1.37 |
| today's gap | -2 to -0.5% | 5,772 | 9.0% | 1.37 |

Fingerprint (DOWN): yesterday's move = under -3%; yesterday's move = +3%+; yesterday's volume vs 20-day = 2x+; yesterday's range vs 20-day = 2x+; yesterday vs 20-day high / low = closed above 20-day high; yesterday vs 20-day high / low = closed below 20-day low; today's gap = under -2%; today's gap = +2%+; first bar volume vs 20-day = 2-3x; first bar volume vs 20-day = 3x+

| Score | Find stock-days | Find big-move rate | Find lift | 2024 stock-days | 2024 rate | 2024 lift |
|---|---|---|---|---|---|---|
| 1+ | 19,857 | 11.0% | 1.68 | 15,430 | 14.0% | 1.52 |
| 2+ | 8,300 | 14.6% | 2.21 | 6,599 | 17.1% | 1.85 |
| 3+ | 4,084 | 17.7% | 2.69 | 3,034 | 20.6% | 2.23 |
| 4+ | 2,106 | 20.7% | 3.14 | 1,403 | 23.0% | 2.48 |
| 5+ | 925 | 23.2% | 3.54 | 581 | 25.8% | 2.79 |
| 6+ | 122 | 45.9% | 6.98 | 91 | 38.5% | 4.16 |

## B. Follow trades

Shapes: 192; cells with 60+ find trades: 1,143. **Kept (60%+ won and profit at stress, find AND 2024): 0.** Shuffled situations: [3, 1, 0] kept by chance.

### Every day (no situation), best 20

| Trade | Situation | Find trades | Won | Avg win | Avg loss | Rs a trade (stress) | 2024 trades | Won | Rs a trade (stress) |
|---|---|---|---|---|---|---|---|---|---|
| T1 yesterday -3% closing at its low / short / first bar same way, in at 9:30 / target 2.0% / stop first bar's other end | every day | 1000 | 45.5% | 2,115 | 1,732 | -132 | 935 | 43.3% | -270 |
| F1 fingerprint 4+ / short / first bar same way, in at 9:30 / target 1.5% / stop first bar's other end | every day | 823 | 50.2% | 1,727 | 1,727 | -144 | 546 | 47.1% | -394 |
| F1 fingerprint 4+ / short / first bar same way, in at 9:30 / target 2.0% / stop first bar's other end | every day | 823 | 46.3% | 2,009 | 1,723 | -145 | 546 | 41.6% | -461 |
| T1 yesterday -3% closing at its low / short / first bar same way, in at 9:30 / target 1.5% / stop first bar's other end | every day | 1000 | 49.1% | 1,780 | 1,733 | -158 | 935 | 48.2% | -244 |
| T1 yesterday -2% closing at its low / short / first bar same way, in at 9:30 / target 2.0% / stop first bar's other end | every day | 2151 | 43.0% | 1,968 | 1,538 | -180 | 2032 | 42.7% | -218 |
| T1 yesterday -2% closing at its low / short / first bar same way, in at 9:30 / target 1.5% / stop first bar's other end | every day | 2151 | 46.4% | 1,705 | 1,539 | -184 | 2032 | 46.8% | -209 |
| T1 yesterday -3% closing at its low / short / first bar same way, in at 9:30 / target 2.0% / stop 1% | every day | 1123 | 41.1% | 2,192 | 1,591 | -185 | 1081 | 38.7% | -280 |
| F1 fingerprint 2+ / short / first bar same way, in at 9:30 / target 2.0% / stop first bar's other end | every day | 3526 | 43.5% | 1,947 | 1,574 | -193 | 2767 | 42.9% | -247 |
| T1 yesterday -2% closing at its low / short / first bar same way, in at 9:30 / target 2.0% / stop 1% | every day | 2299 | 42.3% | 1,988 | 1,532 | -194 | 2221 | 42.0% | -195 |
| T1 yesterday -3% closing at its low, volume 1.5x+ / short / first bar same way, in at 9:30 / target 1.5% / stop first bar's other end | every day | 321 | 46.7% | 1,698 | 1,572 | -194 | 241 | 48.1% | -250 |
| T1 yesterday -2% closing at its low / short / first bar same way, in at 9:30 / target 1.5% / stop 1% | every day | 2299 | 46.0% | 1,709 | 1,539 | -194 | 2221 | 45.9% | -201 |
| T1 yesterday -3% closing at its low / short / first bar same way, in at 9:30 / target 1.5% / stop 1% | every day | 1123 | 45.5% | 1,813 | 1,600 | -197 | 1081 | 43.5% | -270 |
| F1 fingerprint 3+ / short / first bar same way, in at 9:30 / target 2.0% / stop first bar's other end | every day | 1703 | 44.2% | 2,012 | 1,688 | -204 | 1229 | 43.3% | -264 |
| F1 fingerprint 2+ / short / first bar same way, in at 9:30 / target 1.5% / stop first bar's other end | every day | 3526 | 46.6% | 1,683 | 1,581 | -210 | 2767 | 46.2% | -277 |
| F1 fingerprint 4+ / short / first bar same way, in at 9:30 / target 2.0% / stop 1% | every day | 976 | 41.0% | 2,114 | 1,577 | -214 | 722 | 38.8% | -267 |
| F1 fingerprint 4+ / short / first bar same way, in at 9:30 / target 1.0% / stop first bar's other end | every day | 823 | 57.0% | 1,209 | 1,755 | -216 | 546 | 57.1% | -314 |
| F1 fingerprint 4+ / short / first bar same way, in at 9:30 / target 1.5% / stop 1% | every day | 976 | 45.1% | 1,772 | 1,583 | -221 | 722 | 43.6% | -285 |
| F1 fingerprint 3+ / short / first bar same way, in at 9:30 / target 1.5% / stop first bar's other end | every day | 1703 | 47.5% | 1,718 | 1,696 | -224 | 1229 | 46.7% | -289 |
| F1 fingerprint 2+ / short / first bar same way, in at 9:30 / target 2.0% / stop 1% | every day | 3892 | 41.5% | 1,964 | 1,534 | -230 | 3244 | 40.6% | -231 |
| F1 fingerprint 2+ / short / first bar same way, in at 9:30 / target 1.5% / stop 1% | every day | 3892 | 45.1% | 1,690 | 1,540 | -232 | 3244 | 43.9% | -278 |

### Highest win rates (find), best 15

| Trade | Situation | Find trades | Won | Avg win | Avg loss | Rs a trade (stress) | 2024 trades | Won | Rs a trade (stress) |
|---|---|---|---|---|---|---|---|---|---|
| F1 fingerprint 4+ / buy / first bar same way, in at 9:30 / target 1.0% / stop first bar's other end | market so far up | 61 | 65.6% | 1,208 | 2,275 | -141 | 32 | 62.5% | -62 |
| F1 fingerprint 4+ / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | NIFTY DOWN | 95 | 65.3% | 1,157 | 2,014 | -94 | 53 | 54.7% | -685 |
| F1 fingerprint 2+ / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | market so far up | 119 | 64.7% | 976 | 1,549 | -65 | 133 | 44.4% | -790 |
| T1 yesterday -3% closing at its low / short / first bar same way, in at 9:30 / target 1.0% / stop first bar's other end | NIFTY DOWN | 452 | 63.3% | 1,237 | 1,704 | 7 | 320 | 55.6% | -304 |
| T1 yesterday -3% closing at its low / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | market so far flat | 337 | 63.2% | 1,124 | 1,754 | -85 | 242 | 57.9% | -248 |
| T1 yesterday -3% closing at its low / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | NIFTY DOWN | 364 | 63.2% | 1,175 | 1,950 | -126 | 230 | 49.1% | -619 |
| T1 yesterday -3% closing at its low, volume 1.5x+ / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | NIFTY DOWN | 73 | 63.0% | 1,161 | 1,844 | -100 | 45 | 40.0% | -867 |
| F1 fingerprint 3+ / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | NIFTY DOWN | 256 | 62.5% | 1,190 | 1,849 | -100 | 156 | 51.3% | -596 |
| F1 fingerprint 3+ / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | NIFTY SIDEWAYS | 197 | 61.4% | 1,090 | 1,981 | -245 | 142 | 62.0% | -91 |
| F1 fingerprint 4+ / short / first bar same way, in at 9:30 / target 1.0% / stop first bar's other end | NIFTY SIDEWAYS | 147 | 61.2% | 1,201 | 1,898 | -151 | 70 | 60.0% | -156 |
| F1 fingerprint 3+ / short / break of the first bar, next bar / target 1.0% / stop 1% | market so far up | 69 | 60.9% | 1,092 | 1,472 | -61 | 76 | 36.8% | -765 |
| F1 fingerprint 4+ / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | NIFTY SIDEWAYS | 106 | 60.4% | 1,199 | 2,064 | -244 | 44 | 65.9% | -84 |
| T1 yesterday -3% closing at its low / short / break of the first bar, next bar / target 1.0% / stop 1% | NIFTY DOWN | 486 | 60.3% | 1,199 | 1,531 | -35 | 319 | 35.1% | -794 |
| F1 fingerprint 2+ / short / break of the first bar, next bar / target 1.0% / stop first bar's other end | NIFTY DOWN | 729 | 59.9% | 1,141 | 1,809 | -191 | 431 | 46.6% | -720 |
| T1 yesterday -2% closing at its low / short / first bar same way, in at 9:30 / target 1.0% / stop first bar's other end | NIFTY DOWN | 880 | 59.9% | 1,235 | 1,514 | -18 | 658 | 54.1% | -258 |

Cells with profit at stress in both find and 2024 (30+ trades): 1 of 1143.

