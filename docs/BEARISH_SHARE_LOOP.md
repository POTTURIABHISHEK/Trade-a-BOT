# Bearish share-shorting loop

Made by `tools/bearish_share_loop.py` (1 Dec 2026), after family C of `docs/BEARISH_95_RESULT.md` failed.
**Ceiling** = share of trades a *perfect* exit (the day's best price after entry) would win after costs (about 0.175% round trip on Rs 60,000). No real exit rule can beat it.

## Why entry at the call fails (development, 98 calls)

- After a bearish call (average about 13:00) NIFTY falls further by 15:15 on only 51% of calls: the move has mostly happened.
- Round-trip cost is about 0.175% of the trade; the weakest share's median best fall after the call is 0.44%.
- So even with perfect exits only about 65% of trades can win. Target and stop changes cannot pass that.

## Rounds (development, Oct 2022-Dec 2024)

| Round | Trades | Ceiling | Best setting (win rate among profitable) | Won | Net Rs | Worst |
|---|---|---|---|---|---|---|
| S0 entry at the call (baseline) | 98 | **70%** | target 1.0%, stop none | 49.0% | 1,141 | -1,711 |
| S1 wait for a 0.2% bounce, then short | 51 | **76%** | target 0.2%, stop none (none profitable with 30+ trades) | 72.5% | -8,960 | -2,173 |
| S2 wait for a 0.5% bounce, then short | 32 | **81%** | target 0.2%, stop none (none profitable with 30+ trades) | 81.2% | -7,493 | -1,995 |
| S3 short on a break of the day's low | 50 | **92%** | target 0.5%, stop none | 78.0% | 2,615 | -2,314 |
| S4 at the call, only if 20% or fewer shares are up | 40 | **82%** | target 0.5%, stop none | 77.5% | 282 | -1,711 |
| S5 basket: 5 weakest shares, Rs 12,000 each | 98 | **74%** | target 1.0%, stop none (none profitable with 30+ trades) | 29.6% | -11,351 | -1,370 |
| S6 0.5% bounce + 20% or fewer shares up | 20 | **75%** | target 0.2%, stop none (none profitable with 30+ trades) | 75.0% | -6,323 | -1,995 |

## Chosen on development, checked on 2025-26

2025-26 was already used once for the bearish question, so this is a **second use: indicative, not a clean test**.

| Part | Setting | Trades | Ceiling | Won | Net Rs | Avg win | Avg loss | Worst |
|---|---|---|---|---|---|---|---|---|
| development | S3 short on a break of the day's low, target 0.5%, stop none | 50 | - | 78.0% | 2,615 | 186 | -421 | -2,314 |
| 2025-26 | same | 81 | 74% | 58.0% | -8,264 | 184 | -498 | -1,393 |

## Verdict (1 Dec 2026)

- **No round reaches 95%, even on development.** The best, S3 (short when the weakest share breaks its day's low),
  won 78.0% on development (ceiling 92%) but **58.0% won, Rs -8,264 in 2025-26**. The gain did not carry over.
- Waiting for a bounce (S1, S2, S6) raises the win rate (72-81%) but loses money: small targets win often but cannot
  pay the 0.175% round-trip cost and the occasional large loss.
- A five-share basket smooths single-share noise but pays five sets of charges: 29.6% won.
- Why it cannot reach 95%: after the call NIFTY falls further only half the time, and costs need a 0.175%+ fall just
  to break even. A strategy that wins 95%+ must risk much more than it earns per trade (like the naked option sells),
  and one loss then removes many wins.
- 100% accuracy is not a reachable target for any market strategy; a backtest showing 100% means it was fitted to
  the past. Loop stopped here: more rounds checked again on 2025-26 would be fitting to those days.
