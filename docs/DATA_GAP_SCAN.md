# Gap scan of the 2022 to 2024 download (29 Nov 2026)

Data only. **No strategy was run and no profit was worked out.** The scan covers each day's 200 busiest NSE stocks.

## Overall: good enough to test, with the points below
| Check | Found |
|---|---|
| NSE sessions | 743, of which 724 can be tested |
| Stock-days usable by the breakout test | 136,544 of 144,800 (**94.3%**) |
| Daily traded volume against NSE | Over 99.8% of 143,977 compared stock-days are within 90% to 110% |
| Daily high and low against NSE (after allowing one price scale) | About 96% within 0.5%; 451 (0.3%) differ by more than 2%. Cause not checked |
| Impossible candles | 36 in the stock-days looked at |
| Late time stamps | Only 3 to 21 January 2022 (15 days). Every other day through 2024: under 0.5% of stocks |

## Gaps
### 1. 19 days are not tested
| Reason | Days |
|---|---|
| Special short sessions (weekend or festival): partial or no candles | 2022-10-24, 2023-11-12, 2024-01-20, 2024-03-02, 2024-05-18, 2024-11-01 |
| Ordinary day, **no candles** from Kotak | 2022-06-16 |
| Ordinary day, Kotak data starts about 10:47 | 2022-05-04 |
| Ordinary days with many **opening minutes missing** | 2022-02-24, 03-31, 04-01, 04-04, 04-12, 04-13, 04-18, 04-25, 04-26; 2023-09-13, 09-18 |

So **13 ordinary days are lost**, including 24 February 2022, which our understanding is was a very volatile day. Missing prices are not filled in. A test cannot say what a strategy would have done on these days.

### 2. Stocks that Kotak does not have
16 names are not in Kotak's current list: DHANI, GSPL, HDFC, HFCL, IDFC, INFIBEAM, INOXLEISUR, JPASSOCIAT, MINDTREE, MOREPENLAB, PEL, RAJESHEXPO, RELINFRA, SRTRANSFIN, TATAMTRDVR, TV18BRDCST. Several are probably merged, renamed or removed companies (not checked). Past results may look **better or worse** than reality. Listed stock-days in this group: 3,240 (2.2%).

### 3. Other skipped stock-days (breakout test)
| Reason | Stock-days |
|---|---|
| Earlier opening volume missing (mostly warm-up, new entries to the list, or gaps) | 4,345 |
| No minute data that day | 3,143 |
| Earlier daily history short, or a move over 20% (possible split) | 768 |

Missing first five minutes: 1,849 stock-days in 2022, 293 in 2023, 46 in 2024. So **2022 is the weakest year**.

### 4. Splits look like price crashes
40 listed stock-days have an opening "gap" of 20% or more against NSE's previous close. Many match split or bonus sizes (about -50% or -90%); company records were not checked. The breakout rule does not use the gap. On such a day its opening volume can look too high, because the share count changed. The old-strategy retest treats these gaps as unknown.

### 5. The price filter reads later-adjusted prices (fault in our code)
The breakout rule says "keep price at least Rs 100". The code reads Kotak's price, which is **lowered after later splits and bonuses**. A stock really priced above Rs 100 then can look cheaper, which uses knowledge from the future.
- About **3,500 stock-days (about 2.5%)** fall on the wrong side of Rs 100 (estimate: counted where the two price scales differ by more than 3%).
- Most: NMDC, ASHOKLEY, CANBK, ADANIPOWER, MOTHERSON, BEL.
- **Fixed (approved by the owner on 29 Nov 2026, before any result):** the filter now uses NSE's official opening price of that day.
- The old-strategy retest already uses NSE's price for its Rs 50 minimum.
