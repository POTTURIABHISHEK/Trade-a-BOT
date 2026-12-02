# Strategy candidates (updated 29 Nov 2026)

**None of these is approved, tested here or ready to trade.** This is a limited search, not a complete review. The "Read" column says how much of each source was actually read.

## Main finding
In the sources found, **none shows that any of these intraday rules makes money on NSE stocks after costs, and none gives a proven table of which rule to use in which market condition.** The table below is a list of things to test.

## Which idea to test, and when

| Market situation | Idea to test | Evidence found | Read | Priority |
|---|---|---|---|---|
| A stock with unusually high volume in its first minutes (often news) | **Opening range breakout with a volume filter** | Strongest lead. US working paper, positive in its own backtest. Not NSE | Paper text | **1** |
| Trending day | **Trend with VWAP** (average traded price weighted by volume) | Weak. The authors' study is on a US index fund; others question its cost assumptions | Search summaries only | 2 |
| Range-bound day | **Return to VWAP** | No study of this exact rule found. General research says short-term reversal gains shrink after costs | Search summaries only | 3 |
| Last 30 minutes of a trending day | Market intraday momentum | Peer-reviewed, but not India, no trading costs, and our rules close trades from 3:10 PM | Parts of paper | Set aside |
| Opening gap | Gap continuation or reversal | No NSE gap study found. The earlier project's gap-fade rules did not hold up on held-back data | Search summaries only | Later |
| Unclear day, stress, trading halt, or no matching tested idea | **No trade** | Approved rule | | Always |

The owner's own ideas are still waiting to be written down.

## Idea 1 in detail: opening range breakout
Source: [Zarattini, Barbon and Aziz, working paper, 2024](https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content). Not found as a peer-reviewed journal article in this search.

**Rules as written in the paper**
1. Stocks: opening price over $5, 14-day average volume at least 1,000,000 shares, 14-day normal daily movement (ATR) over $0.50.
2. First-5-minute volume at least equal to its 14-day average; take the 20 highest.
3. First candle up: buy only, on a break of its high. Down: short only, on a break of its low. Open equals close: nothing.
4. Stop: 10% of the 14-day ATR from the entry. No target. Close at the end of the day.
5. Risk 1% per position, up to 4 times borrowed buying power.

**Reported results, US stocks, 2016 to 2023**

| Version | Total return | Yearly | Sharpe ratio |
|---|---|---|---|
| 5-minute, no volume filter | 29% | 3.2% | 0.48 |
| 5-minute, volume filter, top 20 | 1,637% | 41.6% | 2.81 |
| 15-minute, volume filter | 272% | 17.4% | 1.43 |
| 30-minute, volume filter | 21% | 2.3% | 0.21 |
| 60-minute, volume filter | 39% | 4.1% | 0.40 |

**Why we cannot rely on these numbers**
- Costs stated are commission only. A text search found no mention of slippage.
- A text search found no separate out-of-sample (held-back) test.
- The author affiliations include trading businesses (Concretum Research, Peak Capital Trading and Bear Bull Traders).
- Up to 20 positions and borrowed buying power. Our rules allow 2 open positions and no borrowing, so the results do not carry over.
- The paper lists market conditions and news as future work.
- A [blog replication](https://www.mql5.com/en/blogs/post/776235) of a related earlier rule, on five index products with **no stock filter**, found no result clearly different from zero after costs. Its author sells trading tools. It is not a test of the stock filter.

## Gap found in our data: 15-minute candles are too coarse for this stop
Checked 29 Nov 2026 on `data/intraday_prices_with_gaps/main_set`, 204 stocks with at least 500 days, using only days with at least 20 candles and no impossible rows (191,508 stock-days):
- Middle daily ATR: 2.78% of price, so the paper's stop is about **0.28%** of price.
- The first 15-minute candle was bigger than that stop on **96.1%** of stock-days (middle size 3.8 stops).
- 66.8% of all 15-minute candles were bigger than the stop.

Inside such a candle we cannot know the order of entry, stop and recovery. A wider stop would be a **different strategy** that the paper does not support. Finer data is needed, probably 1-minute; whether 5-minute is enough has not been checked.

## Costs matter with a tight stop (illustration, not measured)
With Rs 30,000 in one stock (suggested, not approved) and a 0.28% stop, the planned price loss is about Rs 84. **If** charges plus slippage were 0.10% for a round trip (an assumption), they would be about Rs 30: more than a third of that amount. Real charges and slippage must be measured.

Results of the earlier tool's strategies are in `OLD_STRATEGY_REVIEW.md`.

A test plan for our version of idea 1, with a cost calculation using the test's own code, is in `ORB_TEST_PLAN.md`. It is proposed, not approved.

## Other sources
| Source | What it says | Read |
|---|---|---|
| [Baltussen, Da, Lammers, Martens, Journal of Financial Economics, 2021](https://www3.nd.edu/~zda/intramom.pdf) | On 60+ futures, the day's earlier return predicts the last 30 minutes. A text search found no India terms. The strategy figures ignore costs; the authors say many investors might not profit after them | Parts of paper |
| [Siddiqui and Misra, Journal of Asset Management, 2025](https://ideas.repec.org/a/pal/assmgt/v26y2025i5d10.1057_s41260-025-00418-y.html) | India: intraday overreaction linked to **next-day** returns. Not an intraday-only rule | Abstract only |
| [VWAP trend, authors' summary](https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/) | Positive result on a US index fund | Search summary only |
| [Community discussion of that paper](https://www.quantconnect.com/forum/discussion/16706) | Doubts about its assumptions | Search summary only |

[SEBI's study of individual intraday cash traders](https://www.sebi.gov.in/reports-and-statistics/research/jul-2024/study-analysis-of-intraday-trading-by-individuals-in-equity-cash-segment_84946.html) reports that most lost money in FY23. This search saw only a summary of it.

## How online strategies are used
- We collect **ideas and rules** and write our own code. We do not run downloaded trading code.
- Every idea passes the same tests, with pass rules **written before** the test.
- The more ideas we try, the more likely one looks good by luck. Every version tried is counted.
- More strategies cannot remove every unusual situation. With no approved match, the tool keeps cash.

## Condition rule card (fill before testing any idea)
Approved approach, 29 Nov 2026: see section 7 of `ARCHITECTURE.md`. Buy and short get separate cards.

1. Name, version, source, and permission to use it
2. Buy or short
3. Required conditions: fact, comparison, number, data source, and when it is known
4. Do not trade if
5. Time window, and when a suggestion expires
6. Entry trigger and maximum entry distance and delay
7. Stop-loss, target or trailing rule, time limit, warning signs
8. Data needed
9. Assumed charges, delay and slippage
10. Pass numbers, **written before the test**
11. Which past period is kept unused for the final check
12. Every version tried, and every result, including failures

### Plain-words form for the owner
> When ____ and ____ happen, **buy / short**. Enter at ____. Stop at ____. Exit when ____. Do not trade if ____.
