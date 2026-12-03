# Intraday loop: plan (written 3 Dec 2026, before any result)

Owner (3 Dec 2026): intraday must meet the same conditions the F&O system met, with a better ROI than F&O, using
the F&O method (situations, plan before results, fixed pass marks, loops, worst-month fixes) and the F&O business
rules. Both instruments: NIFTY options in-day and shares in-day. Capital: the same Rs 1.5 lakh as F&O (owner).
Research only: nothing here trades until the owner approves a card.

## Prices: real, both periods

- NIFTY options: `data/options_end_of_day/index_options_daily.csv` has each contract's real OPEN, HIGH, LOW, CLOSE
  every day, 2022 to 27 Nov 2026. A trade is entered at the OPEN and leaves at the CLOSE the same day (on its
  expiry day: settled at the NIFTY close). Both legs need a real open (volume of 100+ contracts that day).
- Shares: NSE's daily files (open, high, low, close, previous close), 2022 to 27 Nov 2026. Entered at the open,
  out at the close, or at the stop / target from the day's high / low.
- One day's high / low does not say which came first. **When a stop and a target could both have been reached,
  the stop is assumed (the worse case).** An option stop on the sold leg is assumed filled at the stop price plus
  slippage; the hedge is assumed sold at its day low (the worse case).
- Situations use only what is known at 9:15: the previous days' prices and VIX, and the opening gap.

## Costs

- Options: Kotak Rs 10 an order, exchange, SEBI, STT 0.1% on sales, stamp, GST (as F&O); 0.125% STT on an expired
  in-the-money bought leg. Slippage **base 1 point a leg each way; stress 2 points** (the open is often thinner).
- Shares: Kotak intraday charges as `config/orb_test.toml`; slippage base 0.05% a side, stress 0.10%.

## Business rules (as F&O)

- Rs 1.5 lakh. Options: 1 lot (65) a trade; capital of a spread = wing x 65 less the credit; all spreads opened on
  a day within Rs 1.5 lakh; a trade that could lose more than Rs 31,500 is not allowed.
- Shares: each trade Rs 1.5 lakh of shares (Kotak intraday margin about 20%, so Rs 30,000 margin), at most 5 a day;
  a stop is required so that no trade can lose more than Rs 31,500 (a stop of 3% or less does that).
- No new trade in a month that has lost 20%.

## Pass marks (fixed now; the same as F&O round W1, plus ROI)

On Rs 1.5 lakh, at BASE costs, each of development 2022-24 and final 2025 - 27 Nov 2026:
1. 90%+ of trades won; 2. worst month -20% or better; 3. largest drawdown 30% or less; 4. every year profitable;
5. **ROI a month above F&O's** in the same period (F&O round W1: 2022-24 **5.56%**, 2025-26 **6.59%**,
   whole **6.00%**); 6. still profitable at STRESS costs; 7. at least 100 trades in development.

## Method (the loop)

- **Find (2022-23):** a cell = situation x trade shape. A cell is kept if, in 2022-23 at base costs: 20+ trades,
  90%+ won, profit, and profit at stress costs.
- **Confirm (2024):** a kept cell must again be 90%+ won and profitable in 2024 (at least 5 trades).
- **Portfolio (2022-24):** confirmed cells are taken each day in the order of their 2022-24 return on capital,
  each distinct trade once, within the Rs 1.5 lakh. Scored by the pass marks.
- **Final (once per round):** only a portfolio passing every mark on 2022-24 is run once on 2025 - Nov 2026.
- **Next round:** written in `docs/INTRADAY_LOOP_LOG.md` BEFORE its result, from what failed (the context file
  `docs/INTRADAY_LOOP_CONTEXT.md` lists what was tried, so rounds do not repeat). The loop ends when a portfolio
  passes, or when a round adds nothing new: then the honest ceiling is reported.

### Situations (known at 9:15)

Opening gap of NIFTY (or of the share): down 0.5%+, down 0.15-0.5%, flat, up 0.15-0.5%, up 0.5%+; previous day's
move (down 1%+, down, up, up 1%+); VIX the previous close (under 12, 12-15, 15-20, 20+); NIFTY above / below its
20-day average; expiry day or not (options); weekday. Each alone, and every pair of them, plus "every day".

### Trade shapes

- Options, CREDIT only (the 90% mark rules out buying options): put spread, call spread, iron condor; the sold
  strike 0.5%, 0.75%, 1%, 1.5% or 2% from the NIFTY open; wing 100, 200 or 300 points; nearest expiry (0 days on an
  expiry day); stop on the sold leg at 2x or 3x its entry price, or none.
- Shares: buy or short at the open; target 0.5%, 1%, 2% or none; stop 1%, 2% or 3%; out at the close otherwise.
  Universe: the 100 shares with the most money traded over the previous 20 days, price Rs 100+ (earlier days only).

## Caution

Thousands of cells are tried; some will pass 2022-23 by luck. That is why 2024 confirms and the final period is
opened once a round. Every round, pass or fail, is reported. Results that need a stop also depend on the
worse-case ordering above; intraday minute prices for 2025-26 are not saved, so that cannot be checked further.
