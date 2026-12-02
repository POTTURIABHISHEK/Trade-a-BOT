# Bullish-day strategy, round 2

Made by `tools/bullish_loop2.py`; plan `docs/BULLISH_95_PLAN.md` (Round 2). A trade wins if its result after all charges is above zero. Option entry prices are estimates. Development Oct 2022-Dec 2024.

## Spread: development

Settings tried: 162. Passing development (95%+ won, profit, 30+ trades): **21**.

Highest win rates among profitable settings with 30+ trades:

| Family | Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 |
|---|---|---|---|---|---|---|---|---|
| A | S3 spread 2.0% below, 800 pts, E1 [F1 all] | 54 | 100.0% | 72,986 | 1,352 | 0 | 302 | 0 |
| A | S3 spread 2.0% below, 800 pts, E1 [F3 previous VIX 18 or less] | 51 | 100.0% | 62,214 | 1,220 | 0 | 302 | 0 |
| A | S3 spread 2.0% below, 500 pts, E1 [F1 all] | 53 | 100.0% | 56,659 | 1,069 | 0 | 354 | 0 |
| A | S3 spread 2.0% below, 500 pts, E1 [F3 previous VIX 18 or less] | 50 | 100.0% | 49,297 | 986 | 0 | 354 | 0 |
| A | S3 spread 2.5% below, 800 pts, E1 [F1 all] | 34 | 100.0% | 36,387 | 1,070 | 0 | 302 | 0 |
| A | S3 spread 2.5% below, 800 pts, E1 [F3 previous VIX 18 or less] | 31 | 100.0% | 29,312 | 946 | 0 | 302 | 0 |
| A | S3 spread 2.0% below, 300 pts, E1 [F1 all] | 44 | 100.0% | 26,635 | 605 | 0 | 307 | 0 |
| A | S3 spread 2.5% below, 500 pts, E1 [F1 all] | 30 | 100.0% | 25,721 | 857 | 0 | 332 | 0 |

**Chosen on development:** S2 spread 2.0% below, 800 pts, E1 [F1 all]: 65 trades, 95.4% won, Rs 73,750.

**2025-26 (second look):** 75 trades, **88.0% won**, Rs 26,788, avg win 1,651, avg loss -9,132, worst -24,369, losses over Rs 300: 4. **Pass: NO.**

## Share buy: development

Settings tried: 54. Passing development (95%+ won, profit, 30+ trades): **0**.

Highest win rates among profitable settings with 30+ trades:

None profitable with 30+ trades.

Nothing to take to the final check.

## Information only: the best development spreads on 2025-26 (third look, not the rule's choice)

| Setting (one at a time, credit after charges Rs 300+, hold to expiry) | Trades | Won | Net Rs | Avg loss | Worst |
|---|---|---|---|---|---|
| sold 2.0% below, bought 800 pts lower | 62 | 93.5% | +25,966 | -20,506 | -24,369 |
| same, premiums 20% lower | 46 | 93.5% | -21,825 | -24,037 | -25,758 |
| same, 2 points per fill | 57 | 93.0% | +16,586 | -20,635 | -24,499 |
| sold 2.0% below, bought 500 pts lower | 62 | 93.5% | -7,965 | -21,584 | -25,275 |

100% won in development (54 trades) became 93.5% in 2025-26: development had no sharp fall after a bullish call.

## Verdict, round 2

- **Spread: does not reach 95% on unseen days** (rule's choice 88.0%; best development settings 93.5%). Losses are rare
  but about Rs 20,000-25,000 each; the result turns negative if real premiums are 20% lower.
- **Share buy: cannot reach 95%.** 0 of 54 settings were profitable: charges and slippage (about 0.13% a trade) exceed
  what shares move after a bullish call (NIFTY: 53% up, median +0.02% to the close).
- The loop stops here: further rounds on the same years would fit noise (development 100% -> 93.5% shows it).
  Real evidence now needs live-recorded option quotes.
