# Market condition on saved history

Made by `tools/describe_saved_days.py` from the saved NIFTY and India VIX daily files, 2016-11-28 to 2026-11-27 (2470 NSE weekdays). Each day uses only data finished by that day's close.
Weekend special sessions are not required in index files (owner decision, 1 Dec 2026): 10 skipped (2019-10-27, 2020-02-01, 2020-11-14, 2023-11-12, 2024-01-20, 2024-03-02, 2024-05-18, 2025-02-01, 2026-02-01, 2026-11-08).

Weekday NSE days still missing (fill with `tools/fill_index_gaps.py`):
- NIFTY: 0 (none)
- India VIX: 0 (none)
The rules are **proposed**. This shows how often each description appears. **It does not show that any description predicts prices or helps to make money.** The other five factors need intraday, breadth or calendar data and are not covered.

## A. Strict: every NSE weekday must be present (how the tool behaves now)

### Direction

| Result | Days | Share |
|---|---|---|
| unclear | 980 | 39.7% |
| sideways | 819 | 33.2% |
| bullish | 506 | 20.5% |
| bearish | 165 | 6.7% |

Why a day was unclear:

| Result | Days | Share |
|---|---|---|
| the signals do not agree on bullish, bearish or sideways | 835 | 33.8% |
| most of the recent move happened in one day, which is not yet a trend | 86 | 3.5% |
| not enough history yet | 59 | 2.4% |

### Volatility

| Result | Days | Share |
|---|---|---|
| normal | 1040 | 42.1% |
| calm | 588 | 23.8% |
| high | 421 | 17.0% |
| unknown | 252 | 10.2% |
| extreme | 169 | 6.8% |

## B. For comparison only: gaps not checked, only that the newest day is present

### Direction

| Result | Days | Share |
|---|---|---|
| unclear | 980 | 39.7% |
| sideways | 819 | 33.2% |
| bullish | 506 | 20.5% |
| bearish | 165 | 6.7% |

Why a day was unclear:

| Result | Days | Share |
|---|---|---|
| the signals do not agree on bullish, bearish or sideways | 835 | 33.8% |
| most of the recent move happened in one day, which is not yet a trend | 86 | 3.5% |
| not enough history yet | 59 | 2.4% |

### Volatility

| Result | Days | Share |
|---|---|---|
| normal | 1040 | 42.1% |
| calm | 588 | 23.8% |
| high | 421 | 17.0% |
| unknown | 252 | 10.2% |
| extreme | 169 | 6.8% |

## How steady is the direction?
In view B the direction label changed 463 times in 2470 days.

## Newest saved day, 2026-11-27 (strict)
- Direction: **bullish**. price above a rising fast average, which is above the slow average
- Volatility: **normal**. VIX 16.55 is above 74% of the past 252 days
