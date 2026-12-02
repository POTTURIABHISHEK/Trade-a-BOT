# Short-term research: test plan (30 Nov 2026) - Round 1 of the target search

**Status: rules APPROVED by the owner on 30 Nov 2026** ("approve round 1 rules"). No result exists. The real run also
needs the corporate-action record and confirmed charges. Research only: no suggestion and no trading.
The search framework in `TARGET_SEARCH_PLAN.md` was approved on 30 Nov 2026.

Data check: `SHORT_TERM_DATA_CHECK.md`.

## 1. What the target asks of this test
8% a month on Rs 60,000 is **Rs 4,800 a month on average, about Rs 2.88 lakh profit over the five choosing years**.
These rules allow 4 holdings of at most Rs 15,000, so even fully invested, the holdings together would have to gain
8% a month after costs, on average. Nothing tested in this project is close. The money rules are not loosened to
reach the target. Results are reported as they come out.

## 2. What the data check found
- 2,229 NSE daily files, 2016 to 2024: no unreadable, impossible or repeated share rows.
- **NSE's files do not adjust for splits and bonuses** (all 7 known examples).
- 109 large overnight price breaks among widely traded shares; 104 have a common split or bonus size. Size is only a guess.
- Small bonuses and splits, rights and dividends cannot be found from prices.
- The NIFTY file starts on 28 Nov 2016 and has a few missing days from 2017.

## 3. Needed first: the corporate-action record
A dated list of splits, bonuses, rights and demergers for 2016 to 2024, from NSE's website (Corporate Actions page),
**downloaded by the owner by hand** and saved in `data/corporate_actions/` unchanged. The owner checks NSE's terms for
private use.
- Splits and bonuses: earlier prices and volumes are adjusted by the stated ratio.
- Every large price break among the shares used is compared with the record. A break the record explains is
  adjusted; one it does not explain **stays as a real price move** (so a real crash counts as a loss). All are counted.
- Rights and demergers: a share gets no new entry for 250 trading days after; a trade open across one is closed at the
  last close before it.
- If the record and prices disagree, the case is listed and handled as in section 11, without looking ahead.

## 4. Fixed rules for all ideas
| Item | Rule |
|---|---|
| Shares | Top 200 by middle daily traded value over the earlier 120 days, chosen again every 21 days. Series EQ. Price Rs 100 or more (actual price that day). Includes shares that later stopped trading |
| Direction | Buy only. No borrowing |
| Timing | Signal from a day's closing figures; buy at the next day's open |
| Market filter | New buys only when an equal-weight index of the 200 shares is above its own 200-day average |
| Money (research only) | Rs 60,000; at most 4 holdings; at most Rs 15,000 each; at most Rs 600 planned loss each; whole shares |
| Stop | Entry minus a multiple of the 20-day average daily range. If a day opens below the stop, the sale is at that open |
| Share stops trading | Sold at its last price less 10% |
| Dividends | Not added (returns slightly understated) |

## 5. Costs (to be confirmed with Kotak before the run)
Assumed until confirmed: brokerage 0.25% a side; securities tax 0.1% a side; stamp 0.015% on buys; exchange and SEBI
fees about 0.0035% a side; 18% GST on brokerage and fees; Rs 25 depository charge for each sale.
Slippage: 0.15% a side normal, 0.30% a side higher. **Income tax on gains is not included.**

## 6. The only versions (6)
| No. | Idea | Buy when | Stop | Sell when |
|---|---|---|---|---|
| 1A | Trend breakout | Close above the highest close of the past 55 days, volume at least 1.5 times the 20-day average | 2 ranges | Close below the lowest close of the past 20 days, or after 60 days |
| 1B | Trend breakout | The same with 120 days | 2 ranges | The same |
| 2A | Pullback in an uptrend | Above the 200-day average, and 3 lower closes in a row | 2 ranges | First close above the 5-day average, or after 10 days |
| 2B | Pullback in an uptrend | Above the 200-day average, and 7% or more below the highest close of 10 days | 2 ranges | The same |
| 3A | Relative strength | Every 21 days, the strongest by the 6 months ending 1 month earlier | 3 ranges | At the next 21-day review, if no longer in the strongest 10 |
| 3B | Relative strength | The same with 12 months | 3 ranges | The same |

When there are more signals than free places: 1 takes the largest volume ratio, 2 the largest fall, 3 the largest rise.
No other version is added after results are seen.

## 7. Periods
| Period | Use |
|---|---|
| 2016 | Only to build averages |
| 2017 to 2021 | Choosing: all 6 versions |
| 2022 to 2024 | Check: **one** version, run once. These years have been seen in this project's intraday work, so this is not fully unseen |
| 2025 to 2026 | Final check, once, only with the owner's separate approval |

## 8. Pass marks: the target
A version meets the target only with **every mark in section 1 of `TARGET_SEARCH_PLAN.md`**: 8% a month on average
on Rs 60,000, largest fall no more than Rs 9,000, profit in each year also with higher slippage, enough trades
(100 choosing, 50 check), and profit without the 5 best trades.

- **Choosing years (2017 to 2021):** all 6 versions. Among those that meet the target, the one with the **smallest
  largest fall** goes to the check.
- **Check (2022 to 2024):** that one version, once.
- **Stop rule:** if no version meets the target in the choosing years, 2022 to 2024 is not run for this round. If the
  chosen one misses it in the check, this round ends.
- Also reported, but it cannot turn a miss into a pass: yearly return against largest fall, and holding the NIFTY
  index over the same dates (its figure leaves out dividends).

These marks replace the six marks proposed earlier today, and the later proposal of 8% a year. Changed before
any result existed.

## 9. What every result shows
Monthly ROI, yearly ROI, win rate, number of trades, average holding days, largest fall, charges, slippage, results
with higher slippage and without the 5 best trades, and NIFTY over the same years. With 6 versions tried, the best one
can look good partly by luck.

## 10. Still needed before the real run
1. The corporate-action record, 2016 to 2024, in `data/corporate_actions/`.
2. Kotak's delivery charges, entered in `config/swing_test.toml`.

## 11. Details filled in while building (written before any result)
The approved rules left these open. The owner may change them **before** the real run, not after.
- **Daily range:** that day's high minus low, averaged over the last 20 days, signal day included.
- **Breakout:** "past 55 or 120 days" means the days before the signal day. The volume average is the 20 days before it.
- **200-day and 5-day averages, 10-day high:** include the signal day.
- **Pullback order:** 2A ranks by the fall over the 3 days; 2B by the fall from the 10-day high.
- **Relative strength:** a month is 21 trading days. Candidates are the strongest 10; the strongest fill free places.
  A place emptied by a stop stays empty until the next review.
- **Selling:** an exit signal at the close is sold at the next open. "After 10 or 60 days" counts days held.
  The stop also works on the buying day. Each day: sales at the open, then buys, then stops, then new signals.
- **Size:** whole shares within Rs 15,000, Rs 600 from entry to stop (before costs and gaps) and the cash left.
  Profit never raises the limits.
- **Share list:** until 120 earlier days exist, the days available are used (at least 60), so the market index can have
  200 days early in 2017. A share must have traded on at least 60 of those days and one of the last 5.
  While the 200-day index average is not known, nothing is bought.
- **Renamed shares:** joined when a new name carries the same share code (ISIN).
- **Stopped trading:** no price for 10 trading days in a row: sold at the last price less 10%.
- **Record against price:** on a split or bonus date, if the price move differs from the recorded ratio by more than
  25%, the case is listed. This is only known from that day's price, so **nothing is sold the day before**. A holder
  gets whichever is worse, adjusted or not adjusted. No new buy from the next day for 250 trading days.
  This can make results look worse than real life, never better on that day.
- **A split or bonus line whose ratio cannot be read stops the run.**
- **Relative strength reviews** are every 21 trading days counted from the period's first day.
- **A period's end:** open holdings are sold at the last close. Each period starts with no holdings.
- **Monthly ROI:** change in value at each month's last close, open holdings included, on Rs 60,000.
- **GST** is charged on brokerage and exchange and SEBI fees. The Rs 25 depository charge is a flat amount.
