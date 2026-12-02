# Live in-day check: rules, version in-day-1

Fixed 1 Dec 2026, **before any live check was recorded**. Comes from `docs/INTRADAY_95_FINAL.md` (round C0, level 0.98:
93.0% right on 79% of 2025-26 days, using a 48-share copy of NIFTY). Live, the owner types the **real NIFTY 50** value,
so the copy's error (the main cause of misses) is gone. Only live days can show whether that lifts it to 95%.

**A checker, not a strategy:** no buy or sell suggestion, no order, no connection. Trading in the call's direction
after the call lost money in every test (`docs/INTRADAY_95_STRATEGY_RESULT.md`).

## The rule

The day's nature = NIFTY close vs previous close: bullish +0.25% or more, bearish -0.25% or less, sideways between.

At a checkpoint, `move` = NIFTY now vs the previous close, in %. `need` = 3.4965 x (0.2 x sqrt(time left / 375 min) + 0.001).

- `move >= 0.25 + need` -> **CALL BULLISH**
- `move <= -0.25 - need` -> **CALL BEARISH**
- `|move| <= 0.25 - need` -> **CALL SIDEWAYS** (only possible at 15:15)
- otherwise -> **WAIT**

| Checkpoint | Bullish if move at least | Bearish if move at most | Sideways if within |
|---|---|---|---|
| 10:15 | +0.89% | -0.89% | never |
| 11:15 | +0.83% | -0.83% | never |
| 12:15 | +0.76% | -0.76% | never |
| 13:15 | +0.67% | -0.67% | never |
| 14:15 | +0.57% | -0.57% | never |
| 15:15 | +0.39% | -0.39% | ±0.11% |

## Recording rules

- Checkpoints: 10:15, 11:15, 12:15, 13:15, 14:15, 15:15 India time. A check **counts** only if it is saved within
  10 minutes after its checkpoint; checks at other times are saved as "not counted".
- The previous close must be saved (option 1 of the tool) and must be the last market day; otherwise no check.
- The first counted CALL of the day is final. After it, the tool refuses further checks that day.
- Nothing saved is changed or deleted by the tool. Rows store the rules version; a change = a new version.

## Pass mark

Judged at **100 counted calls**. **Passes if 95 or more are right (95%)** and calls were made on at least 30% of the
days that had any counted check. Until then: "too early to judge". The mark is never lowered.
