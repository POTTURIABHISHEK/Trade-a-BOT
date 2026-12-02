# Earlier strategies: what can be carried over (29 Nov 2026)

**Based on reading the old tool's saved results, notes and parts of its code. Nothing in the old folders was run or changed.** Most numbers were not re-checked by re-running. Old tests used other data, stocks and costs.

## Same-day (intraday) ideas
| Old idea | What the saved result shows | Use now? |
|---|---|---|
| Opening range breakout, **first 30 minutes**, 15-minute candles | 24 versions on 53 stocks and 24 on 203. In the later (test) years **none made money after costs**. Before costs all were slightly up (0.03% to 0.18% a trade); costs were about 0.22% to 0.25% | Not as it was. **A warning for the new test** |
| Follow or fade a big move later in the day | 0 of 52 versions positive after costs in both periods | No |
| First-30-minute follow and fade; 856 feature combinations | Simple rules lost in both halves; no combination looked good even in the first half | No |
| Daily open-to-close setups, 2,534 combinations | 69 passed on older years, 11 held up; all 69 together averaged -0.10% a trade | No |
| 16 classic stock ideas | 1 passed: a hold-for-20-days idea, not same-day. The same-day ones lost | No |
| Gap fade (FIRE and Systems E, F, H) | Gains depend on buying or selling at the 9:15 **opening price**. In the gap timing test, entry at 9:30 gave -0.50% a trade. Later 15-minute and recorded-day tests lost | No |
| Gap down of 3% or more, buy | A first scan (measured from the open) looked good. At 9:30 with realistic slippage it lost | No |
| Large first-30-minute rise (1.5 times normal daily movement), buy at 9:45 | Before costs +0.24% and +0.29% against a 0.22% cost level: almost nothing left. 60 groups were examined, so it may be luck | Weak lead only |
| 15-minute and 1-hour chart engine | Very few or losing trades | No |

## A trap found in an old result
`gap_timing` shows "enter 9:15 only if the first 15 minutes moved toward the fill": 70% to 73% winning trades. **This cannot be traded.** The code buys or sells at the 9:15 price only after seeing where the first candle closed (`gap_timing.py`, lines 55 to 57 and 94). It must never be used as evidence.

## Not same-day
| Old idea | Saved result | Why not now |
|---|---|---|
| Weekly option selling (V2) | One lot positive in backtest on end-of-day prices | Needs about Rs 1.95 lakh margin (the app's figure); capital is Rs 60,000. A large market move can lose a big share of it |
| One-day option condor (V3) | Turns negative at 2 points slippage | Not reliable |
| Swing | 17.9% a year falls to 2.7% when only stocks known at the time are used | Headline used later knowledge |
| Investor rotation | Best old candidate; falls above 50% | Long-term investing, chosen on the same history. A separate project if wanted |

## What is worth keeping: checks and habits
| Lesson | In the new tool |
|---|---|
| Enter only at a price that could really have been traded | Test engine enters after the opening range; checked by tests |
| Choose stocks using only what was known then | Done for the stock list. The Rs 100 price filter is being checked in the gap scan |
| Write pass marks first, count every version, keep a period unused | Done |
| Costs decide tight-stop strategies | Costs are in the test; real charges still need confirming |
| Day-type detector | Market conditions exist as facts. Old filtered versions did not make the gap trades profitable |
| One stock per sector, stop after losses | In the new limits |
| Weekly and monthly loss limits (old chart engine) | **Not in the new limits. Owner's decision** |

## Effect on the plan
1. **Do not change the approved test `orb-in-1` because of these results.** It is a different rule (first 5 minutes, only the 20 busiest openings, 1-minute candles), but the old 30-minute results say costs may well beat it.
2. In the old 203-stock test, the least bad breakout versions needed volume of at least twice normal. This is an idea for a **later, separately counted version**, not a change now. It was seen on dates that overlap the new test period, so it would not be fresh evidence there.
3. No old same-day strategy is ready to be added.
4. Years 2025 and 2026 were already used for the old gap rules.

## Where the evidence is
Old tool `output/`: `intraday_scan*.txt`, `intraday_gaps_wide.txt`, `intraday_gapdown.txt`, `_first30.log`, `_setup_scan2.log`, `_zoo.log`, `_gap_timing.log`. Folder `Abhi-Trading-backtest-2026-11-28`: `gap15`, `full`, `daytype`, `final`, `system_check`.
