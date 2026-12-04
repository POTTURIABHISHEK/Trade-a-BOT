# Capital allocation tool: plan, version 2 (4 Dec 2026)

**Status: BUILT 4 Dec 2026 (steps 1, 3 and 4 below); step 2 (the paper systems calling the plan) waits for the owner's OK because it changes paper-trading code.**
The first plan starts with the five segments, rupees or percent for each amount, and a loss limit that stops new entries only.
Owner's request (4 Dec 2026): allocate an amount to particular segments (F&O, intraday, long term, short term), and the tool
must be **fully customisable**: the owner decides every number. Version 1 proposed fixed percentages and gates; the owner
rejected that. In version 2 the tool proposes nothing: it holds the owner's choices, checks that they add up, warns about
risks, and enforces them. It moves no money and sends no order.

## 1. What is customisable (everything the owner enters)

**Plan level**
- Total amount to manage (type a number, or later "use the broker balance").
- Cash reserve: a rupee amount or a percentage, or none.
- Borrowed money / leverage: off or on (off by default, as in `risk_limits.toml`).
- Several saved plans with names (for example "Normal", "Careful month", "Test"). Switch between them; each change is logged
  with date, old value, new value and the owner's reason.

**Bucket level** (the five segments are there from the start; the owner can rename, add, hide or delete buckets, for
example "Gold", "Emergency", "Savings")
| Setting | Choices |
|---|---|
| Amount | rupees, or % of the total (switch either way) |
| On / off | off = the bucket gets nothing and its money returns to unallocated |
| Mode | PAPER or REAL. REAL also needs that segment's order approval (separate switch, `TRADING_AUTOMATION_PLAN.md` section 4) |
| Largest single trade / position | rupees or % of the bucket |
| Loss limit per day, per month | rupees or %; at the limit new entries in that bucket stop |
| Pause at fall from its highest value | % (pauses the bucket, never sells anything) |
| What happens to profit | stays in the bucket / goes to the reserve / goes to another named bucket, at month end |
| Notes | free text shown beside the bucket |

**Moving money:** the owner moves an amount from one bucket (or the reserve) to another with one action and a reason. The
tool refuses to move money that open positions are using, and says how much is free.

## 2. Hard blocks and warnings (the tool never decides for the owner)

| Kind | Examples | Owner can override? |
|---|---|---|
| **Block** (the plan cannot be saved) | buckets plus reserve add up to more than the total; a negative amount; a percentage over 100; REAL mode on a segment whose order switch is off | No |
| **Warning** (shown in plain words, owner types a reason to keep it) | a bucket below its tested size ("F&O's tested system needs Rs 1,50,000; this is Rs 1,00,000"); one bucket over a share the owner picks; the worst-case loss of one trade over the bucket's own loss limit; a segment whose rule has not passed its test; leverage on | Yes, with a reason that is logged |

So the owner may allocate to intraday or short term today, even though no rule has passed there. The tool says so every time the
screen is opened, and the segment stays PAPER until the owner turns its order switch on himself.

## 3. How it is enforced

1. The Risk Manager (`src/abhi_trader/risk/check_limits.py`) reads the saved plan before every new entry: bucket free money,
   largest trade, daily and monthly loss, pause state. A failed check means no new trade; exits and protection are never blocked.
2. A rupee is never counted in two buckets: used money is measured per bucket from the paper or real positions.
3. The Stop switch and the tool's other safety checks stay stronger than any allocation.
4. If the plan file is missing, unreadable or does not add up, **all new entries are blocked** ("unclear means no new trade").

## 4. The screen ("Money plan", login needed)

```
Total  Rs [ 3,00,000 ]   Reserve [ 15 ] %  = Rs 45,000     Plan: [ Normal v ] [Save as...]
Segment      On  Mode   Amount        Used     Free    Biggest trade  Month loss limit  Pause at fall
Long term    [x] PAPER  [ 1,00,000 ]  98,000    2,000   [10,000]       [ 5,000 ]         [ 25 %]
F&O          [x] PAPER  [ 1,50,000 ]  71,000   79,000   [31,500]       [30,000 ]         [ 20 %]
Intraday     [ ] PAPER  [         0 ]       0        0   [      ]       [      ]          [   %]
Short term   [ ] PAPER  [         0 ]       0        0   [      ]       [      ]          [   %]
IPO          [x] -      [    15,000 ]       0   15,000   one application
+ Add bucket
Unallocated Rs 20,000     Warnings: F&O worst case Rs 31,500 is over its Rs 30,000 month limit  [keep: reason ____ ]
Move money:  from [F&O v]  to [Long term v]  Rs [      ]  reason [        ]  [Move]
```
Every field is editable; changes are saved only when the checks in section 2 pass; the change log is shown under the table.

## 5. Where things live

- The owner's plan and its log: `data/capital/plan.json` and `data/capital/plan_log.csv` (his own figures, so kept on his
  machine or server, never committed; `data/` is already ignored).
- `config/capital_allocation.toml`: only the **defaults for a first empty plan** and the wording of the warnings. The
  owner's numbers are not hard-coded anywhere.
- `src/abhi_trader/risk/capital_plan.py`: loads, checks (blocks and warnings), saves with the log, moves money. Pure functions.
- `src/abhi_trader/dashboard/web_app.py`: `GET /api/capital` and `POST /api/capital` (login needed, same safety checks as the Stop switch).
- `frontend/src/pages/CapitalPage.tsx`: the screen above.

## 6. Build order (each step tested; nothing trades)

| Step | Work |
|---|---|
| 1 | `capital_plan.py` with tests: blocks, warnings, percentage / rupee switch, move money, log, missing file blocks entries |
| 2 | Hook into `check_limits.py` for the PAPER systems (F&O and long term) so their bucket limits apply to paper trades |
| 3 | `/api/capital` routes and tests (no login = refused; a bad plan is refused) |
| 4 | The Money plan screen and its screen tests |
| 5 | Replace the old Rs 60,000 in `risk_limits.toml` with the plan (it does not match the paper systems' Rs 1.5 lakh and Rs 1 lakh) |

## 7. Not in this tool

Moving real money in the bank or broker, placing orders, tax advice, and promises of profit. Past test results are not future
results. Real orders stay off until each segment's order switch is turned on in writing by the owner.

## 8. Small things for the owner to confirm (the tool works without these; they only set the first screen)

1. Start with the five segments listed, or an empty plan?
2. Percentages and rupees both, as drawn above?
3. Should a bucket's loss limit pause only new entries (proposed) or also close its open trades?
