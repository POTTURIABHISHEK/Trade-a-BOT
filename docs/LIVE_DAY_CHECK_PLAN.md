# Live day-nature check: rules, version 1 (fixed 1 Dec 2026, before any call was recorded)

The owner asked for a live checker of the day's nature, built from what the day studies found. **It is a checker, not
a strategy: it gives no buy or sell suggestion, places no order and connects to nothing.** The owner types the prices.

## What it says before 9:15
| Item | Rule | Why it is in |
|---|---|---|
| Size warning: **strong** | Previous India VIX close 25 or more, or up 10% or more that day | 2017-2024: a big swing on 132 of 177 days (75%; any day 25%) |
| Size warning: **take care** | Not strong, and NIFTY moved 1% or more the previous day | 2017-2024: 98 of 306 days (32%). **Weak; little gain in 2024** |
| Size warning: **none** | Neither | It does not mean a quiet day: more than half of past big swings had no warning |
| Past trend | The existing bullish / bearish / sideways / unclear rules on earlier closes | A description only |
| **Direction today** | **Always "not known"** | Before-open calls matched like random guessing; 0 of 18 9:45 clues passed |
| Turn during the day | Not known | Nothing found to tell it beforehand |

## At the open (a note, not scored as a prediction)
- Past trend bullish and NIFTY opens 0.5% or more down: **weak start**. Such days ended below the previous close
  74% of the time (23 days), but did **not** fall more than usual after the open.
- Nothing is added at 9:45: no clue passed.

## Recording rules
- A call **counts** only if it is saved before 9:15 India time on its own day. A later one is saved as "not counted".
- One call per day. A saved call is never changed or deleted by the tool.
- The earlier prices must run up to the last market day. If weekdays are missing, the owner must confirm the market
  was closed on each of them; otherwise no call is made. Unknown is never treated as true.
- Every call stores the rules' version. Any change to a rule is a new version, scored separately.
- The files are on this PC and could be edited by hand; the tool cannot prevent that.

## How it is judged after the day
- **Big swing:** (high - low) / previous close is **1.304% or more** (the top quarter of 2017-2024; fixed now).
- Also recorded, for information: close against previous close (up 0.25%+, down 0.25%+, flat), and whether the day
  turned (0.75%+ to one side of the open, closing on the other).

## Pass mark for the size warning
Judge only when there are **120 or more counted and scored days**, with **25 or more warned days** and **10 or more
big-swing days**. It passes if big swings come at least **10 points** more often on warned days than on days with no
warning, and that difference beats **990 of 1,000** random re-sortings. Until then every figure is "too early to
judge". The mark is never lowered. This takes about six months or longer.

Past trend is shown against what happened, for information; it is not a direction call and has no pass mark.
