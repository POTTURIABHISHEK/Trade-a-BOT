# Paper trading runbook (round-W1 system)

Paper only: the tool has no order code. Kotak data is for personal use only. The key is typed in the window,
hidden, and never saved.

## The four segments

| Segment | Paper trading? | How |
|---|---|---|
| Intraday (shares) | Watch only | No share strategy has passed its test; the in-day day call runs inside Live Paper Day |
| F&O | Yes: round-W1 system, Rs 1.5 lakh | **Live Paper Day.bat**, every market day |
| Long term | Yes: momentum top 10, Rs 1 lakh, 6-month hold | **Automatic** while the dashboard is open: at start and every weekday after 19:15 (NSE's daily files first, owner-approved 2 Dec 2026), or **Run paper trading now** on the Long term page, or **Long Term Paper Trading.bat** (docs/TRADING_AUTOMATION_PLAN.md) |
| Short term (swing) | No | Round 1: 0 of 6 versions met the target |

**Paper trading preflight.bat** shows all four in one list.

## Business rules (enforced in the code, whatever a card says)

- F&O: 1 lot (65) per trade; a trade that could lose more than Rs 31,500 is refused; all open spreads within
  Rs 1.5 lakh; no new trade once the month has lost 20% (Rs 30,000); live bid / ask with a full lot only.
- The **Stop switch** (dashboard System page, or `python -I tools/stop_switch.py stop "why"`) stops every new paper
  trade: F&O entries and long-term buys. Held long-term shares are still sold on time; open spreads still settle.
- Not yet reconciled: `config/risk_limits.toml` (Rs 60,000, Rs 300 a trade, 2 open positions) was written for
  intraday shares. The F&O paper system goes beyond it by design. **Before any real money the owner must decide
  which limits apply.**

## Once (setup)

1. Double-click **Paper Trading Preflight.bat**. Every line must be OK or WARN; a STOP must be fixed first. It also
   runs the paper-trading tests.
2. Optional: double-click **Install Morning Start.bat** once. Windows then opens Live Paper Day at 09:20, Monday to
   Friday, while you are logged in. Undo it with **Remove Morning Start.bat**.
3. Type NSE's holiday list for the coming year into `config/market_holidays.toml` when NSE publishes it (December).
4. Keep the PC plugged in and set to never sleep (the preflight check shows this).

## Every market day

| Time | What happens | You |
|---|---|---|
| before 10:15 | Live Paper Day opens: the preflight check runs, then the day starts | Type `yes`, then paste the Kotak key (hidden) |
| start | Missing finished days are asked for (Enter takes Kotak's close and VIX); holidays are found by themselves | Type open, high, low if asked |
| 10:15 - 15:15 | In-day checkpoints, news, live quotes saved | Nothing |
| 15:05 | Situation check with the live bid / ask; the system takes its trades within Rs 1.5 lakh; an ORDER TICKET is shown per trade | Read the ticket |
| 15:31 | Every open spread is marked at its real cost to close; the ACCOUNT line is shown | Nothing |
| 15:46 | Today's prices are saved from Kotak | Close the window after "Day done." |

## If something goes wrong

- **The window closed or the PC restarted:** start Live Paper Day again. A trade already saved is never taken
  twice. If you start it after 15:15, no trade is taken that day (the tested system decides at 15:05), but the
  close is marked and today's prices are saved.
- **"another Live Paper Day window is already running":** use the open window and close the new one.
- **STOPPED / UNEXPECTED ERROR:** the reason is in `data/live_day_check/logs/live_paper_day_<day>.log`. Start
  again after fixing it.
- **DATA FLOW FAILED:** Kotak gave no price (key expired, Kotak down). Use **Live Day Check.bat** by hand that day.
- **A trade is skipped with "a real order could not be placed":** the live bid / ask had less than one lot (65).
  This is correct: the tested system does not take that trade.

## Where the record is (data/, never committed)

- `data/live_day_check/portfolio_paper.csv`: every trade taken or skipped, with the reason.
- `data/live_day_check/portfolio_mark_to_market.csv`: the daily cost to close each open spread.
- `data/live_day_check/live_quotes.csv`: every live quote (slippage evidence).
- `data/live_day_check/logs/`: one log per day.
- **Live Day Check.bat**, option 9: the situation page and the paper account.

## The paper month (to 7 Dec and on)

Rules do not change during the paper period. A change to the paper-trading code needs the owner's OK, the full test
suite passing and its own commit (CHANGELOG.md). The preflight check warns if paper-trading code differs from the
last commit.
