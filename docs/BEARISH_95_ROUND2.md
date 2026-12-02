# Bearish-day strategy, round 2

Made by `tools/bearish_loop2.py`; plan `docs/BEARISH_95_PLAN.md` (Round 2). A trade wins if its result after all charges is above zero. Option entry prices are estimates. Development Oct 2022-Dec 2024 (98 bearish calls); 2025-26 149 calls.

## Bear call spread: development

Settings tried: 216. Passing development (95%+ won, profit, 30+ trades): **0**.

Highest win rates among profitable settings with 30+ trades:

| Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 | Pass |
|---|---|---|---|---|---|---|---|---|
| S3 bear call spread 1.5% above, 800 pts, E1 [F1 every bearish call] | 38 | 92.1% | 22,533 | 1,353 | -8,270 | -14,307 | 3 | no |
| S3 bear call spread 1.5% above, 500 pts, E1 [F1 every bearish call] | 38 | 92.1% | 11,526 | 1,079 | -8,749 | -14,602 | 3 | no |
| S3 bear call spread 1.5% above, 800 pts, E1 [F3 previous VIX 18 or less] | 36 | 91.7% | 15,741 | 1,229 | -8,270 | -14,307 | 3 | no |
| S3 bear call spread 1.5% above, 500 pts, E1 [F3 previous VIX 18 or less] | 36 | 91.7% | 7,006 | 1,008 | -8,749 | -14,602 | 3 | no |
| S3 bear call spread 1.5% above, 300 pts, E1 [F1 every bearish call] | 34 | 91.2% | 7,640 | 1,095 | -8,764 | -14,636 | 3 | no |
| S3 bear call spread 1.5% above, 300 pts, E1 [F3 previous VIX 18 or less] | 32 | 90.6% | 2,974 | 1,009 | -8,764 | -14,636 | 3 | no |
| S2 bear call spread 2.0% above, 800 pts, E1 [F1 every bearish call] | 46 | 89.1% | 22,034 | 787 | -2,043 | -8,286 | 2 | no |
| S2 bear call spread 2.0% above, 500 pts, E1 [F1 every bearish call] | 46 | 89.1% | 15,621 | 637 | -2,097 | -8,456 | 2 | no |
| S2 bear call spread 2.0% above, 800 pts, E1 [F3 previous VIX 18 or less] | 44 | 88.6% | 16,614 | 688 | -2,043 | -8,286 | 2 | no |
| S2 bear call spread 2.0% above, 500 pts, E1 [F3 previous VIX 18 or less] | 44 | 88.6% | 11,840 | 572 | -2,097 | -8,456 | 2 | no |

**Chosen on development:** S3 bear call spread 1.5% above, 800 pts, E1 [F1 every bearish call]: 38 trades, 92.1% won, Rs 22,533.

## 2025-26 (second look for bearish options)

| Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 | Pass |
|---|---|---|---|---|---|---|---|---|
| chosen setting | 64 | 90.6% | -43,806 | 1,694 | -23,673 | -48,697 | 6 | no |
| same, premiums 20% lower | 50 | 90.0% | -91,856 | 1,047 | -27,796 | -50,012 | 5 | no |
| same, 2 points per fill | 60 | 90.0% | -53,054 | 1,662 | -23,803 | -48,827 | 6 | no |

## Information only: the 5 best development settings on 2025-26 (not the rule's choice)

| Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 | Pass |
|---|---|---|---|---|---|---|---|---|
| S3 bear call spread 1.5% above, 500 pts, E1 [F1 every bearish call] | 62 | 88.7% | -43,496 | 1,319 | -16,575 | -30,156 | 6 | no |
| S3 bear call spread 1.5% above, 800 pts, E1 [F3 previous VIX 18 or less] | 56 | 92.9% | 3,797 | 1,512 | -18,712 | -48,697 | 4 | no |
| S3 bear call spread 1.5% above, 500 pts, E1 [F3 previous VIX 18 or less] | 54 | 90.7% | 2,666 | 1,218 | -11,398 | -30,156 | 4 | no |
| S3 bear call spread 1.5% above, 300 pts, E1 [F1 every bearish call] | 62 | 88.7% | -5,750 | 1,291 | -10,966 | -17,962 | 6 | no |
| S3 bear call spread 1.5% above, 300 pts, E1 [F3 previous VIX 18 or less] | 54 | 90.7% | 13,502 | 1,176 | -8,821 | -17,962 | 4 | no |

# Round 3: sell into a bounce after the bearish call

Settings tried: 72. Passing development (95%+ won, profit, 30+ trades): **0**.

Highest win rates among profitable settings with 30+ trades (development):

| Setting | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 | Pass |
|---|---|---|---|---|---|---|---|---|
None.

Nothing profitable with 30+ trades on development.

## Verdict, rounds 2-3 (1 Dec 2026)

- **Round 2 (bear call spreads, wide protection, one at a time, Rs 300 credit floor): 0 of 216 passed development.**
  Best 92.1% (38 trades). Its 2025-26 result: 90.6% won, **Rs -43,806**; with premiums 20% lower Rs -91,856.
- **Round 3 (sell into a 0.2-0.5% bounce after the call): 0 of 72**; bounces came on only 7-22 development days,
  too few for 30 trades.
- Why bearish is harder than bullish: far calls carry little premium (the call skew), so the Rs 300 credit floor
  leaves only 1.5%-above strikes, which NIFTY's up-drift and short-covering rallies reach; bearish calls are also
  less sure (91% right vs 96% bullish in 2025-26).
- **The loop stops by the plan's rule** (rounds 1, 2, 3 and the share loop all failed on development). 2025-26 has now
  been looked at twice for bearish options; any further check must use new live paper days.
- What goes to the situation check: the naked call 2% above (round 1, family B: 96.4% development, 94.3% and
  Rs +18,923 on 2025-26, worst Rs -50,228) as card `nifty_call_sell_2pct`, status **tested**. No spread card: they lost.
