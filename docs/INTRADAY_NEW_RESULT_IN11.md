# Intraday round IN11: separate the data first, then find the strategy (shares, daily files)

Plan: `docs/INTRADAY_LOOP_LOG.md`, part 5. Segments use previous closes only (known before 9:15).

Share-days 456,783 (in a segment: 454,991). Shapes 44. Cells tried: 377,784. Kept: **21**.

## Step 1: the map (Jul 2016-24)

| Segment | Share-days | Days | Buy open -> close: won | avg Rs a trade | Closest to 90% (profitable, find years) | Its win rate / 2022-24 |
|---|---|---|---|---|---|---|
| NIFTY UP / VIX under 13 / share above 50-day | 46,449 | 373 | 40.5% | -317 | short at the open, target 0.3%, stop none; gap=up 0.5-2% & NIFTY gap=down | 93.4% / 95.4% (218) |
| NIFTY UP / VIX under 13 / share below 50-day | 19,979 | 373 | 39.7% | -380 | short at the open, target 0.3%, stop none; gap=up 0.5-2% & vs 20-day=5%+ below | 94.1% / 89.0% (291) |
| NIFTY UP / VIX 13-18 / share above 50-day | 65,608 | 533 | 40.0% | -434 | short at the open, target 0.5%, stop none; prev move=up 3%+ & vs 20-day=0-5% below | 91.6% / 87.0% (92) |
| NIFTY UP / VIX 13-18 / share below 50-day | 28,886 | 533 | 38.7% | -502 | short at the open, target 0.3%, stop none; prev move=down 3%+ & NIFTY gap=up big | 98.6% / 82.9% (70) |
| NIFTY UP / VIX 18+ / share above 50-day | 38,219 | 285 | 40.3% | -461 | short at the open, target 0.3%, stop none; prev move=up 1-3% & 5-day move=down 5%+ | 95.6% / 68.8% (32) |
| NIFTY UP / VIX 18+ / share below 50-day | 12,155 | 285 | 38.9% | -475 | short at the open, target 0.3%, stop none; gap=down 0.5-2% & 5-day move=down 5%+ | 96.3% / 90.9% (33) |
| NIFTY SIDEWAYS / VIX under 13 / share above 50-day | 7,267 | 69 | 41.2% | -179 | short at the open, target 0.3%, stop none; gap=up 0.5-2% & prev move=down 1-3% | 96.1% / 88.6% (114) |
| NIFTY SIDEWAYS / VIX under 13 / share below 50-day | 4,920 | 69 | 41.7% | -205 | short at the open, target 0.3%, stop none; prev move=down 3%+ | 97.3% / 85.4% (103) |
| NIFTY SIDEWAYS / VIX 13-18 / share above 50-day | 17,784 | 198 | 41.3% | -376 | buy at the open, target 0.3%, stop none; gap=down 2%+ & NIFTY gap=down big | 96.4% / 100.0% (6) |
| NIFTY SIDEWAYS / VIX 13-18 / share below 50-day | 16,837 | 198 | 41.4% | -333 | buy at the open, target 0.3%, stop none; gap=down 2%+ & 5-day move=down 0-5% | 99.1% / 85.2% (27) |
| NIFTY SIDEWAYS / VIX 18+ / share above 50-day | 9,300 | 112 | 38.9% | -660 | short at the open, target 0.3%, stop none; prev move=up 3%+ & NIFTY gap=up | 98.1% / 94.3% (70) |
| NIFTY SIDEWAYS / VIX 18+ / share below 50-day | 10,222 | 112 | 41.9% | -452 | short at the open, target 0.3%, stop none; prev move=up 3%+ & NIFTY gap=flat | 98.4% / 93.8% (16) |
| NIFTY DOWN / VIX under 13 / share above 50-day | 3,005 | 40 | 40.1% | -498 | short at the open, target 0.3%, stop none; gap=up 0.5-2% & vs 20-day=0-5% above | 94.1% / 87.1% (325) |
| NIFTY DOWN / VIX under 13 / share below 50-day | 3,808 | 40 | 39.9% | -552 | short at the open, target 0.3%, stop none; gap=up 0.5-2% & 5-day move=down 5%+ | 97.4% / 83.1% (166) |
| NIFTY DOWN / VIX 13-18 / share above 50-day | 15,397 | 266 | 39.8% | -579 | short at the open, target 0.3%, stop none; gap=up 0.5-2% & NIFTY gap=flat | 97.1% / 93.9% (374) |
| NIFTY DOWN / VIX 13-18 / share below 50-day | 30,765 | 266 | 40.9% | -561 | buy at the open, target 0.3%, stop none; gap=down 2%+ & vs 20-day=0-5% below | 96.0% / 95.8% (71) |
| NIFTY DOWN / VIX 18+ / share above 50-day | 10,411 | 203 | 43.4% | -347 | buy at the open, target 0.3%, stop none; gap=up 0.5-2% & vs 20-day=5%+ below | 97.6% / 91.1% (90) |
| NIFTY DOWN / VIX 18+ / share below 50-day | 25,182 | 204 | 47.0% | -158 | short at the open, target 0.3%, stop none; prev move=up 3%+ & NIFTY gap=down | 97.7% / 89.5% (86) |

## Step 2: the gaps (per segment, best cell that ALSO holds 85%+ won and profit on 2022-24)

| Segment | Shape | Situation | Find trades / won | 2022-24 trades / won | Return on margin a trade |
|---|---|---|---|---|---|
| NIFTY UP / VIX under 13 / share above 50-day | none | | | | |
| NIFTY UP / VIX under 13 / share below 50-day | short at the open, target 0.3%, stop none | gap=up 0.5-2% & NIFTY gap=down | 111 / 93.7% | 63 / 96.8% | 0.23% |
| NIFTY UP / VIX 13-18 / share above 50-day | short at the open, target 0.5%, stop none | prev move=up 3%+ & vs 20-day=0-5% below | 143 / 91.6% | 92 / 87.0% | 0.30% |
| NIFTY UP / VIX 13-18 / share below 50-day | short at the open, target 0.3%, stop none | prev move=down 3%+ & 5-day move=up 0-5% | 114 / 94.7% | 33 / 90.9% | 0.40% |
| NIFTY UP / VIX 18+ / share above 50-day | short at the open, target 0.5%, stop none | gap=up 2%+ & 5-day move=up 5%+ | 383 / 91.9% | 42 / 88.1% | 0.09% |
| NIFTY UP / VIX 18+ / share below 50-day | short at the open, target 0.3%, stop none | open vs yesterday=above yesterday's high & NIFTY gap=flat | 112 / 95.5% | 35 / 91.4% | 0.37% |
| NIFTY SIDEWAYS / VIX under 13 / share above 50-day | short at the open, target 0.5%, stop none | 5-day move=down 0-5% & NIFTY gap=down | 108 / 82.4% | 331 / 89.7% | 0.49% |
| NIFTY SIDEWAYS / VIX under 13 / share below 50-day | buy at the open, target 0.3%, stop none | gap=down 0.5-2% & VIX=12-15 | 111 / 96.4% | 176 / 94.3% | 0.26% |
| NIFTY SIDEWAYS / VIX 13-18 / share above 50-day | short at the open, target 0.3%, stop none | prev move=down 3%+ & NIFTY gap=up | 151 / 95.4% | 102 / 97.1% | 0.14% |
| NIFTY SIDEWAYS / VIX 13-18 / share below 50-day | short at the open, target 0.3%, stop none | gap=flat & NIFTY gap=down big | 203 / 95.6% | 109 / 98.2% | 0.47% |
| NIFTY SIDEWAYS / VIX 18+ / share above 50-day | short at the open, target 0.3%, stop none | open vs yesterday=above yesterday's high & NIFTY gap=up | 216 / 96.3% | 147 / 94.6% | 0.03% |
| NIFTY SIDEWAYS / VIX 18+ / share below 50-day | short at the open, target 0.3%, stop none | vs 20-day=5%+ above & NIFTY gap=flat | 100 / 97.0% | 24 / 95.8% | 0.37% |
| NIFTY DOWN / VIX under 13 / share above 50-day | none | | | | |
| NIFTY DOWN / VIX under 13 / share below 50-day | short at the open, target 0.3%, stop none | open vs yesterday=inside yesterday's range & NIFTY gap=down | 104 / 94.2% | 140 / 97.1% | 0.39% |
| NIFTY DOWN / VIX 13-18 / share above 50-day | short at the open, target 0.5%, stop none | gap=up 0.5-2% & NIFTY gap=flat | 310 / 93.5% | 374 / 88.8% | 0.44% |
| NIFTY DOWN / VIX 13-18 / share below 50-day | buy at the open, target 0.5%, stop none | gap=down 2%+ & open vs yesterday=inside yesterday's range | 143 / 95.1% | 33 / 90.9% | 0.74% |
| NIFTY DOWN / VIX 18+ / share above 50-day | short at the open, target 0.3%, stop none | gap=up 0.5-2% & NIFTY gap=up | 402 / 95.0% | 385 / 95.6% | 0.11% |
| NIFTY DOWN / VIX 18+ / share below 50-day | short at the open, target 0.3%, stop none | 5-day move=up 5%+ & NIFTY gap=down | 119 / 97.5% | 143 / 93.0% | 0.32% |

## Step 3: kept cells

| Segment | Shape | Situation | Trades 2016-24 | Won (find) | Won (2022-24) | Return on margin |
|---|---|---|---|---|---|---|
| NIFTY SIDEWAYS / VIX 18+ / share below 50-day | short at the open, target 0.5%, stop none | vs 20-day=5%+ above & NIFTY gap=flat | 124 | 96.0% | 91.7% | 1.14% |
| NIFTY SIDEWAYS / VIX 13-18 / share above 50-day | buy at the open, target 0.5%, stop none | prev move=down 3%+ & open vs yesterday=below yesterday's low | 132 | 91.2% | 93.3% | 0.99% |
| NIFTY SIDEWAYS / VIX 18+ / share below 50-day | short at the open, target 0.5%, stop none | gap=flat & NIFTY gap=down big | 456 | 93.2% | 92.2% | 0.90% |
| NIFTY DOWN / VIX 18+ / share above 50-day | short at the open, target 0.5%, stop none | prev move=down 3%+ & NIFTY gap=up | 250 | 93.7% | 91.2% | 0.85% |
| NIFTY SIDEWAYS / VIX under 13 / share below 50-day | buy at the open, target 0.5%, stop none | gap=down 0.5-2% & VIX=12-15 | 287 | 92.8% | 90.3% | 0.83% |
| NIFTY DOWN / VIX 18+ / share below 50-day | short at the open, target 0.5%, stop none | gap=up 2%+ & 5-day move=up 5%+ | 234 | 90.6% | 90.3% | 0.82% |
| NIFTY SIDEWAYS / VIX 13-18 / share below 50-day | short at the open, target 0.5%, stop none | gap=flat & vs 20-day=5%+ above | 168 | 90.9% | 94.4% | 0.77% |
| NIFTY SIDEWAYS / VIX 18+ / share above 50-day | short at the open, target 0.5%, stop none | vs 20-day=0-5% below & NIFTY gap=up | 608 | 90.7% | 92.4% | 0.76% |
| NIFTY DOWN / VIX 13-18 / share below 50-day | buy at the open, target 0.5%, stop none | gap=down 2%+ & open vs yesterday=inside yesterday's range | 176 | 95.1% | 90.9% | 0.74% |
| NIFTY DOWN / VIX 18+ / share below 50-day | buy at the open, target 0.5%, stop none | gap=down 0.5-2% & NIFTY gap=flat | 482 | 92.8% | 91.2% | 0.73% |
| NIFTY DOWN / VIX 18+ / share above 50-day | buy at the open, target 0.5%, stop none | gap=up 0.5-2% & vs 20-day=5%+ below | 214 | 94.4% | 90.0% | 0.70% |
| NIFTY SIDEWAYS / VIX 18+ / share above 50-day | short at the open, target 0.5%, stop none | gap=up 0.5-2% & NIFTY gap=up | 1,189 | 91.1% | 92.4% | 0.69% |
| NIFTY SIDEWAYS / VIX 13-18 / share above 50-day | short at the open, target 0.5%, stop none | prev move=down 3%+ & NIFTY gap=up | 253 | 92.1% | 94.1% | 0.69% |
| NIFTY SIDEWAYS / VIX 18+ / share above 50-day | short at the open, target 0.5%, stop none | prev move=up 3%+ & NIFTY gap=up | 227 | 93.6% | 92.9% | 0.67% |
| NIFTY DOWN / VIX 18+ / share above 50-day | buy at the open, target 0.5%, stop none | vs 20-day=5%+ below & 5-day move=down 5%+ | 355 | 94.3% | 92.0% | 0.62% |
| NIFTY SIDEWAYS / VIX 13-18 / share below 50-day | short at the open, target 0.5%, stop none | gap=up 0.5-2% & NIFTY gap=down | 250 | 91.8% | 93.0% | 0.62% |
| NIFTY DOWN / VIX 13-18 / share below 50-day | short at the open, target 0.5%, stop none | gap=flat & NIFTY gap=down big | 526 | 91.2% | 90.5% | 0.52% |
| NIFTY DOWN / VIX 18+ / share below 50-day | short at the open, target 0.5%, stop none | gap=flat & NIFTY gap=down big | 1,306 | 92.4% | 90.3% | 0.51% |
| NIFTY SIDEWAYS / VIX 18+ / share below 50-day | short at the open, target 0.5%, stop none | gap=up 2%+ & NIFTY gap=up big | 434 | 92.6% | 93.8% | 0.43% |
| NIFTY DOWN / VIX 13-18 / share below 50-day | buy at the open, target 0.5%, stop none | gap=down 2%+ & vs 20-day=0-5% below | 324 | 93.3% | 94.4% | 0.42% |
| NIFTY DOWN / VIX 18+ / share below 50-day | short at the open, target 0.3%, stop none | 5-day move=up 5%+ & NIFTY gap=down | 262 | 97.5% | 93.0% | 0.32% |

## Portfolios (Rs 1.5 lakh; 5 trades a day; -20% month stop)

| Setting | Trades | A month | Won | Net Rs | ROI a month | Worst month | Max drawdown | Every year + | Pass |
|---|---|---|---|---|---|---|---|---|---|
| best 5 cells, Jul 2016-24 (stress 0.19%) | 415 | 4.1 | 89.9% | 91,279 | **0.60%** | -4.0% (2020-09) | 3.0% | NO | no |
| best 5 cells, 2022-24 (stress 0.23%) | 162 | 4.5 | 87.7% | 36,770 | **0.68%** | -3.4% (2024-01) | 2.9% | yes | no |
| best 20 cells, Jul 2016-24 (stress 0.61%) | 1918 | 18.8 | 91.5% | 381,696 | **2.49%** | -13.7% (2024-11) | 8.6% | yes | no |
| best 20 cells, 2022-24 (stress 0.02%) | 684 | 19.0 | 90.2% | 103,880 | **1.92%** | -13.7% (2024-11) | 7.8% | yes | no |
| best all cells, Jul 2016-24 (stress 0.58%) | 1957 | 19.2 | 91.6% | 382,796 | **2.50%** | -13.7% (2024-11) | 8.5% | yes | no |
| best all cells, 2022-24 (stress 0.01%) | 712 | 19.8 | 90.4% | 107,215 | **1.99%** | -13.7% (2024-11) | 7.7% | yes | no |

No portfolio passes every mark on both Jul 2016-24 and 2022-24. Final not run.
