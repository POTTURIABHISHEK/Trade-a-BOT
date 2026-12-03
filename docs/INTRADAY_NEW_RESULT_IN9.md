# Intraday round IN9: shares from the NSE daily files (open to target / stop / close)

Plan: `docs/INTRADAY_LOOP_LOG.md`, part 4. All shares, top 200 by money traded (known the day before), Jul 2016 - Nov 2026. Stop first when the day's range holds both stop and target.

Share-days: 456,783. Shapes: 40. Cells tried: 19,080. Kept: **0**.

## Closest to the 90% rule (profitable cells, 100+ find trades, Jul 2016-21)

| Shape | Situation | Find trades | Won | Net Rs (find) | Return on margin a trade (2016-24) |
|---|---|---|---|---|---|
| short at the open, target 0.5%, stop none | gap=up 2%+ & prev move=down 3%+ | 938 | 93.0% | 3,922 | -0.21% |
| buy at the open, target 0.5%, stop none | gap=down 0.5-2% & NIFTY gap=up big | 843 | 90.3% | 49,570 | 0.12% |
| short at the open, target 0.5%, stop none | vs 20-day=5%+ below & 5-day move=up 5%+ | 725 | 89.0% | 6,630 | -0.17% |
| short at the open, target 0.5%, stop none | open vs yesterday=above yesterday's high & NIFTY gap=down big | 176 | 88.6% | 18,613 | -0.41% |
| short at the open, target 0.5%, stop none | gap=up 0.5-2% & NIFTY gap=flat | 11,461 | 87.7% | 279,371 | -0.00% |
| short at the open, target 0.5%, stop none | gap=up 0.5-2% & NIFTY gap=down | 1,899 | 87.5% | 36,657 | -0.10% |
| buy at the open, target 0.5%, stop none | open vs yesterday=below yesterday's low & NIFTY gap=up big | 475 | 87.4% | 42,041 | 0.04% |
| buy at the open, target 1.0%, stop none | prev move=up 3%+ & open vs yesterday=below yesterday's low | 231 | 87.0% | 86,012 | -0.03% |
| buy at the open, target 1.0%, stop none | gap=down 2%+ & prev move=up 3%+ | 818 | 86.9% | 166,232 | 0.19% |
| short at the open, target 0.5%, stop none | gap=flat & NIFTY gap=down big | 4,830 | 86.4% | 509,631 | 0.23% |

## Best return a trade, whatever the win rate (information only; 300+ find trades)

| Shape | Situation | Find trades | Won | Net Rs (find) | Return on margin a trade (2016-24) |
|---|---|---|---|---|---|
| buy at the open, target none, stop none | gap=down 2%+ & prev move=down 3%+ | 1,287 | 57.2% | 3,946,023 | 7.98% |
| buy at the open, target none, stop none | gap=down 2%+ & 5-day move=down 5%+ | 1,999 | 53.5% | 3,409,124 | 4.67% |
| buy at the open, target none, stop none | prev move=down 3%+ & NIFTY gap=down big | 1,889 | 55.5% | 3,442,143 | 4.05% |
| buy at the open, target none, stop none | prev move=down 3%+ & open vs yesterday=below yesterday's low | 2,358 | 53.9% | 3,843,442 | 3.90% |
| buy at the open, target none, stop none | gap=down 2%+ & vs 20-day=5%+ below | 2,155 | 53.5% | 3,052,000 | 3.72% |
| buy at the open, target none, stop none | gap=down 2%+ & NIFTY trend=below 20-day | 3,159 | 57.7% | 5,321,804 | 3.68% |
| buy at the open, target none, stop none | gap=down 2%+ & NIFTY gap=down big | 3,509 | 57.3% | 5,467,295 | 3.67% |
| short at the open, target none, stop none | gap=up 2%+ & prev move=down 3%+ | 938 | 63.3% | 1,606,027 | 3.62% |
| buy at the open, target none, stop none | gap=down 2%+ & VIX=15-20 | 1,833 | 59.3% | 2,612,165 | 3.56% |
| buy at the open, target none, stop none | gap=down 2%+ & VIX=20+ | 2,477 | 53.2% | 3,211,935 | 3.02% |

No portfolio passes every mark on both Jul 2016-24 and 2022-24. Final not run.

## Check of the best-return cells (information only, Jul 2016-24; 2025-26 not looked at)

Buy at the open, hold to the close, after a 2%+ gap down (with a 3%+ fall the day before, a NIFTY gap down, or
a 5%+ fall over 5 days). Year by year the profit comes from 2016, 2018 and 2020 (crash rebounds); 2022 loses in
all three, 2021 / 2023 near nothing; removing the best 5% of trades removes half to 85% of the profit. As a
portfolio (5 a day): 4.98% a month on 2016-24 but 46.6% won, worst month -87%, drawdown 55%, losing years; on
2022-24 3.52% with a 145% drawdown. Not an edge to trade: a bet on crash rebounds.
