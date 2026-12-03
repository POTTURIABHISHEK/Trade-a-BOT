# Intraday round IN14: shares on real 15-minute bars, bigger wins than losses

Plan: docs/INTRADAY_LOOP_LOG.md part 7 (written before this result). Information only: the owner's 90%-won rule is unchanged; the 60%-won marks below are a proposal for the owner.

Shapes: 144; simulated trades (all shapes, Jul 2022 - Nov 2026): 4,692,488; cells with 60+ find trades: 4,280.

**Cells kept (find Jul 2022-23 AND 2024 marks): 0.** With the situation labels shuffled across days (3 times): [0, 0, 3] kept by chance.

## Every shape on every day (no situation), best 20 by find profit a trade at stress

| Shape | Situation | Find trades | Won | Avg win | Avg loss | Rs a trade (stress) | 2024 trades | Won | Avg win | Avg loss | Rs a trade (stress) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 gap -2-4% / first bar against gap / with first bar / target close | every day | 359 | 47.4% | 2,319 | 1,570 | 121 | 349 | 39.8% | 2,937 | 1,818 | -74 |
| G1 gap +2-4% / first bar against gap / with first bar / target close | every day | 571 | 45.9% | 2,641 | 1,763 | 108 | 638 | 42.0% | 2,513 | 1,823 | -151 |
| G1 gap -2-4% / first bar against gap / with first bar / target 2x risk | every day | 359 | 49.9% | 2,080 | 1,617 | 76 | 349 | 42.1% | 2,419 | 1,842 | -197 |
| G1 gap -2-4% / first bar against gap / with first bar / target 1.5x risk | every day | 359 | 51.5% | 1,936 | 1,627 | 59 | 349 | 45.8% | 2,133 | 1,865 | -182 |
| G1 gap +2-4% / first bar against gap / with first bar / target 2x risk | every day | 571 | 48.0% | 2,225 | 1,789 | -13 | 638 | 44.5% | 2,395 | 1,855 | -113 |
| G1 gap -2-4% / first bar against gap / with first bar / target 1x risk | every day | 359 | 54.3% | 1,574 | 1,637 | -43 | 349 | 50.7% | 1,661 | 1,894 | -241 |
| G1 gap +2-4% / first bar against gap / with first bar / target 1.5x risk | every day | 571 | 49.4% | 2,043 | 1,802 | -53 | 638 | 46.4% | 2,182 | 1,867 | -138 |
| G1 gap +2-4% / first bar with gap / fade first bar / target close | every day | 404 | 28.7% | 3,107 | 1,138 | -69 | 472 | 27.8% | 3,953 | 1,186 | 90 |
| G1 gap +1-2% / first bar against gap / with first bar / target close | every day | 2687 | 42.2% | 2,024 | 1,403 | -106 | 2161 | 43.4% | 2,312 | 1,496 | 7 |
| G1 gap +2-4% / first bar against gap / with first bar / target 1x risk | every day | 571 | 53.9% | 1,624 | 1,854 | -128 | 638 | 52.4% | 1,677 | 1,904 | -179 |
| G1 gap +1-2% / first bar with gap / fade first bar / target close | every day | 1944 | 26.7% | 2,523 | 890 | -129 | 1689 | 27.1% | 2,886 | 913 | -35 |
| G1 gap +2-4% / first bar with gap / fade first bar / target 2x risk | every day | 404 | 38.1% | 1,893 | 1,169 | -152 | 472 | 37.9% | 1,954 | 1,242 | -180 |
| G1 gap -2-4% / first bar with gap / fade first bar / target close | every day | 227 | 26.4% | 3,102 | 1,127 | -160 | 313 | 17.9% | 3,549 | 1,116 | -431 |
| G1 gap +1-2% / first bar against gap / with first bar / target 2x risk | every day | 2687 | 45.4% | 1,680 | 1,433 | -168 | 2161 | 47.9% | 1,936 | 1,544 | -27 |
| G1 gap +2-4% / first bar with gap / fade first bar / target 1.5x risk | every day | 404 | 41.6% | 1,583 | 1,163 | -171 | 472 | 40.0% | 1,591 | 1,225 | -247 |
| G1 gap +1-2% / first bar against gap / with first bar / target 1.5x risk | every day | 2687 | 48.2% | 1,498 | 1,455 | -183 | 2161 | 51.5% | 1,686 | 1,566 | -43 |
| G1 gap -2-4% / first bar with gap / with first bar / target close | every day | 220 | 38.6% | 2,461 | 1,626 | -197 | 275 | 30.9% | 2,565 | 1,979 | -725 |
| G1 gap +1-2% / first bar against gap / with first bar / target 1x risk | every day | 2687 | 53.7% | 1,162 | 1,488 | -216 | 2161 | 57.7% | 1,285 | 1,602 | -86 |
| O1 range 4 bar short / stop other side / target close | every day | 21110 | 44.5% | 1,143 | 1,083 | -244 | 14193 | 45.1% | 1,245 | 1,275 | -288 |
| O1 range 4 bar short / stop other side / target 1x risk | every day | 21110 | 46.0% | 1,076 | 1,093 | -244 | 14193 | 46.7% | 1,178 | 1,283 | -284 |

## Best 20 cells by find profit a trade at stress (any win rate; information)

| Shape | Situation | Find trades | Won | Avg win | Avg loss | Rs a trade (stress) | 2024 trades | Won | Avg win | Avg loss | Rs a trade (stress) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 gap -1-2% / first bar with gap / with first bar / target 2x risk | VIX 18+ & market so far down | 67 | 70.1% | 2,813 | 1,798 | 1,288 | 20 | 45.0% | 4,154 | 2,507 | 341 |
| G1 gap -1-2% / first bar with gap / with first bar / target close | VIX 18+ & market so far down | 67 | 65.7% | 3,057 | 1,733 | 1,264 | 20 | 40.0% | 4,273 | 2,418 | 108 |
| G1 gap -1-2% / first bar with gap / with first bar / target 1.5x risk | VIX 18+ & market so far down | 67 | 74.6% | 2,484 | 1,784 | 1,253 | 20 | 45.0% | 3,602 | 2,507 | 92 |
| G1 gap +2-4% / first bar against gap / with first bar / target close | NIFTY DOWN & VIX 13-18 | 80 | 61.3% | 3,319 | 1,791 | 1,190 | 103 | 45.6% | 2,479 | 1,608 | 107 |
| G1 gap -1-2% / first bar with gap / with first bar / target 2x risk | NIFTY DOWN & market so far down | 148 | 65.5% | 2,811 | 1,813 | 1,069 | 47 | 42.6% | 1,936 | 1,806 | -364 |
| G1 gap -1-2% / first bar with gap / with first bar / target close | NIFTY DOWN & market so far down | 148 | 60.8% | 3,001 | 1,698 | 1,010 | 47 | 38.3% | 1,513 | 1,782 | -671 |
| G1 gap -1-2% / first bar with gap / with first bar / target 1x risk | VIX 18+ & market so far down | 67 | 79.1% | 1,881 | 1,986 | 924 | 20 | 55.0% | 2,781 | 2,774 | 131 |
| G1 gap -1-2% / first bar with gap / with first bar / target 1.5x risk | NIFTY DOWN & market so far down | 148 | 68.2% | 2,387 | 1,798 | 909 | 47 | 44.7% | 1,702 | 1,860 | -419 |
| G1 gap -1-2% / first bar with gap / with first bar / target close | VIX 13-18 & market so far down | 90 | 54.4% | 3,120 | 1,504 | 865 | 133 | 40.6% | 2,032 | 1,952 | -485 |
| G1 gap -1-2% / first bar with gap / with first bar / target 2x risk | VIX 13-18 & market so far down | 90 | 57.8% | 2,826 | 1,560 | 825 | 133 | 42.1% | 1,996 | 1,972 | -452 |
| G1 gap -2-4% / first bar against gap / with first bar / target close | VIX 18+ & market so far up | 109 | 64.2% | 2,057 | 975 | 822 | 1 | 0.0% | nan | 2,997 | -3,144 |
| G1 gap -2-4% / first bar against gap / with first bar / target close | NIFTY UP & VIX 18+ | 116 | 62.1% | 2,155 | 1,048 | 789 | 5 | 0.0% | nan | 2,263 | -2,410 |
| G1 gap -1-2% / first bar with gap / with first bar / target close | NIFTY DOWN & VIX 13-18 | 114 | 55.3% | 2,873 | 1,497 | 769 | 171 | 18.1% | 1,588 | 1,522 | -1,109 |
| G1 gap -1-2% / first bar with gap / with first bar / target 1x risk | NIFTY DOWN & market so far down | 148 | 75.0% | 1,809 | 1,756 | 769 | 47 | 53.2% | 1,464 | 2,001 | -308 |
| G1 gap +2-4% / first bar against gap / with first bar / target close | VIX 13-18 & market so far flat | 142 | 55.6% | 3,067 | 1,796 | 761 | 294 | 48.3% | 2,506 | 1,794 | 133 |
| G1 gap +1-2% / first bar against gap / with first bar / target close | VIX 18+ & market so far down | 124 | 66.9% | 2,062 | 1,448 | 752 | 89 | 15.7% | 1,111 | 1,832 | -1,520 |
| G1 gap +1-2% / first bar against gap / with first bar / target close | VIX under 13 & market so far down | 130 | 53.8% | 2,970 | 1,530 | 744 | 61 | 41.0% | 1,390 | 1,765 | -623 |
| G1 gap -1-2% / first bar with gap / with first bar / target 2x risk | NIFTY DOWN & VIX 13-18 | 114 | 59.6% | 2,553 | 1,587 | 733 | 171 | 22.2% | 1,745 | 1,536 | -958 |
| G1 gap +2-4% / first bar against gap / with first bar / target 2x risk | NIFTY DOWN & VIX 13-18 | 80 | 62.5% | 2,519 | 1,847 | 732 | 103 | 49.5% | 2,127 | 1,674 | 58 |
| G1 gap -2-4% / first bar against gap / with first bar / target 1.5x risk | VIX 18+ & market so far up | 109 | 67.9% | 1,728 | 1,003 | 700 | 1 | 0.0% | nan | 2,997 | -3,144 |

Cells with profit at stress in BOTH find and 2024 (30+ trades in 2024), any win rate: 50 of 4,280; with 60%+ won in both: 4.

