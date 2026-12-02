# Old strategies: independent retest plan

**Written on 29 Nov 2026, before any result of this retest.** The owner asked for the old strategies to be taken and tested again. Only the **rules** are taken from the old tool. No old result and no old test code is used.

## Same for every strategy
| Item | Choice |
|---|---|
| Data | The new Kotak 1-minute download, 2022 to 2024. **2025 and 2026 are not opened** |
| Stocks | Each day's 200 busiest NSE stocks, chosen from earlier days only, with the same cleaning as the new breakout test |
| Money | Rs 30,000 in every trade, one result per trade. This measures the rule itself, without sizing or daily limits |
| Costs | The charges in `config/orb_test.toml`; slippage 0.05% each side (normal) and 0.10% (higher) |
| Entry | The open of the first 1-minute candle at the entry time. No candle within 5 minutes: no trade |
| Stop and target | Checked minute by minute. If both are in one candle, the stop counts. A price that opens past the stop exits at that open |
| Close | Open of the first candle from 3:15 PM (the old rules' time); if none, the last price |
| Earlier-day facts | Gap: NSE official open against NSE previous close. Normal daily movement: 14 earlier days. Normal first-30-minute volume: the stock's last 20 days seen in the test (so none in the first weeks) |

## Strategies and versions
| Group | Rule | Versions |
|---|---|---|
| 30-minute breakout | First 15-minute close beyond the first 30 minutes' range (up to the candle ending 12:00); enter at the next 15-minute open. Stop at the middle or far side; target none, 1.5 or 3 times the risk; volume at least 1 or 2 times normal; with or without the gap pointing the same way | 24 |
| Gap fade, small gaps | Gap at least 0.8% or 1.5%, not extended by the first 30 minutes (0.2% allowance); trade against it at 9:45; stop at the 30-minute extreme; target previous close or none | 4 |
| Big move | At 10:15, 11:45 or 1:15 the move since the open is at least 0.5, 1 or 1.5 times normal daily movement; volume at least 1 or 2 times; follow or fade; no stop or a stop of 1 daily movement | 72 |
| First-30-minute rise | Up at least 1.5 daily movements by 9:45: buy | 1 |
| Gap down | Gap of -3% or more: buy at 9:30 | 1 |
| FIRE | Gap 4% to under 20%, price at least Rs 50, 4 biggest gaps; trade against the gap at 9:17; stop 3.5%; after +2% lock +0.5%; after +2.5% trail by 2.5% (the stop moves only after a candle ends) | 1 |
| System E and System H | Same gaps without a stop: the 5 biggest (E) or 4 biggest (H), entry 9:17 | 2 |

**105 versions that could be traded.** Also shown, **as a check only and never as a result**: FIRE, E, H and Gap down entered at the 9:15 opening price, which could not really have been traded. This shows how much that price assumption adds.

## Pass marks (all must be met, per version)
1. At least 200 trades.
2. Average profit per trade above zero after costs, at normal **and** higher slippage.
3. Above zero after costs in **each** of 2022, 2023 and 2024 (normal slippage).
4. Still above zero without the best 5% of trades.

With 105 versions, some may pass **by luck**. A pass is only a lead. It would need its own full test with money limits, then unused data, then paper trading. Every version is reported, passed or failed.

## Added after the data check, still before any result (29 Nov 2026)
| Change | Why |
|---|---|
| An opening "gap" of 20% or more is treated as unknown, so no gap rule uses it | In 2022 to 2024, 40 listed stock-days showed such a gap. Many match split or bonus sizes (inference): NSE's previous close is not adjusted there. They would look like real falls |
| The Rs 50 minimum (FIRE) uses NSE's official open of that day | Kotak lowers old prices after later splits. Using them would filter stocks with knowledge from the future |

## ROI and win rate (added at the owner's request, before any result)
- **Win rate:** share of trades with a profit after costs.
- **ROI:** a fixed amount of money split equally over each day's trades of a version; each day's average result is added up. Nothing borrowed, nothing compounded. With many trades a day this could not really be done with Rs 60,000, so it is an **estimate**. It is shown for information and is not a pass mark.

## Where this differs from the old rules
- **Stocks:** only the 200 busiest. The old gap results got most of their profit from **smaller stocks** (as the old full-history check reported). This retest **cannot** test those.
- **FIRE:** there are no buy and sell quotes in candle data, so entry is the 9:17 open with assumed slippage, the both-quotes condition is left out, ETFs are not specially removed, and the exit that closes losing buys when the market falls is **left out**. Old sizing by gap size is not used.
- Old breakout and big-move tests used 15-minute candles only. Signals here still use 15-minute closes; fills use 1-minute candles.
- Days where a stock's earlier daily data has a move over 20% are skipped.

## Not retested here
- Option selling: only end-of-day option prices exist, and it needs more margin than Rs 60,000.
- Hold-for-days ideas (swing, 52-week high, investor rotation): not same-day trading; they need a different test.
- The old 15-minute and 1-hour chart engine (many layered indicator rules): not rebuilt yet.
