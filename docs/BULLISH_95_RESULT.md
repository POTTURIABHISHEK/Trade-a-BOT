# Bullish-day strategy: result

Made by `tools/bullish_loop.py`; plan `docs/BULLISH_95_PLAN.md`; development log `docs/BULLISH_95_LOOP_LOG.md`.
Each family's setting was chosen on development only (pass first, then highest win rate among profitable, then profit) and scored **once** on Jan 2025-26 Nov 2026. **Option entry prices are estimates**; lot 65.

| Family | Chosen setting (round) | Part | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| A | spread 1.0% below, 200 pts, E1 (F2 expiry within 2 trading days) | development | 57 | 91.2% | 32,391 | 666 | -445 | -2,056 | 1 | no |
| A | spread 1.0% below, 200 pts, E1 (F2 expiry within 2 trading days) | 2025-26 | 84 | 88.1% | 15,157 | 820 | -4,554 | -12,155 | 8 | no |
| A | same, volatility x0.8 | 2025-26 | 78 | 70.5% | -15,729 | 617 | -2,159 | -12,614 | 9 | no |
| A | same, volatility x1.2 | 2025-26 | 87 | 88.5% | 44,983 | 1,138 | -4,268 | -11,714 | 8 | no |
| A | same, 2 points per fill | 2025-26 | 83 | 79.5% | 4,439 | 783 | -2,777 | -12,284 | 8 | no |
| B | naked put 2.0% below, E1 (F1 every bullish call) | development | 106 | 98.1% | 106,149 | 1,094 | -3,814 | -7,621 | 1 | YES |
| B | naked put 2.0% below, E1 (F1 every bullish call) | 2025-26 | 117 | 95.7% | 92,030 | 1,524 | -15,730 | -23,828 | 4 | YES |
| B | same, volatility x0.8 | 2025-26 | 94 | 94.7% | -9,391 | 861 | -17,208 | -25,585 | 4 | no |
| B | same, volatility x1.2 | 2025-26 | 133 | 95.5% | 227,019 | 2,339 | -11,679 | -21,724 | 4 | YES |
| B | same, 2 points per fill | 2025-26 | 107 | 96.3% | 84,836 | 1,590 | -19,726 | -23,893 | 4 | YES |
| C | buy middle share, target 0.5%, stop 1.0 (F4 strong calls only (NIFTY +1.0% or more at the call)) | development | 17 | 76.5% | 1,148 | 190 | -329 | -541 | 2 | no |
| C | buy middle share, target 0.5%, stop 1.0 (F4 strong calls only (NIFTY +1.0% or more at the call)) | 2025-26 | 27 | 63.0% | -2,323 | 190 | -556 | -703 | 8 | no |

## Limits

- Option entry (and same-day exit) prices are Black-Scholes estimates calibrated on 2022-24 real closes (median error about zero then; 2025-26 real prices were 2-5 points higher, so sold premium may be understated).
- Held positions settle at NIFTY's close on expiry (exact); early exits use real end-of-day put closes.
- Lot 65 for all years. Option margin is not modelled; naked puts need far more than Rs 60,000.
- Calls come from a 48-share NIFTY copy; live calls use the real index.

## Checks after the result (1 Dec 2026)

**Does the bullish call matter?** Control: the same naked put (2% below, held to expiry) entered at 13:00 on EVERY day,
no call: development 401 trades, **95.5% won**, Rs +258,012, worst Rs -24,967; 2025-26 353 trades, **94.6% won**,
Rs +303,912, worst Rs -32,306. With the bullish call: 98.1% / 95.7%. **The high win rate comes from selling far
out-of-the-money puts; the call adds only 1-3 points.**

**Can it be run with Rs 60,000?** No.
- Up to **4 naked puts open at once** (held to the weekly expiry; about 120 days in each period had 2 or more).
  One naked NIFTY put needs far more margin than Rs 60,000; four need several lakh.
- Worst trade Rs -23,828 against the approved Rs 300 per trade, Rs 900 per day and Rs 6,000 pause limits.
- Average loss Rs -15,730 against an average win Rs +1,524: one loss erases about ten wins.
- With premiums 20% lower than estimated, the same trades **lose** money (Rs -9,391).
- The test years hold no crash like March 2020 (the intraday copy starts Oct 2022). A naked put has no floor on loss.

**Spread (affordable, loss capped):** best was 88.1% won, Rs +15,157 in 2025-26, worst Rs -12,155: **fails 95%**.
Any NIFTY spread can lose more than Rs 300 (even 50 points x 65 = Rs 3,250), so the Rs 300 limit rules out all of them.

## Verdict

- **95% won + profit: reached only by naked put selling, on estimated prices.** It fails the owner's risk limits and
  capital, and its edge is put selling in general, not the bullish call.
- Within Rs 60,000 and the approved limits: **no bullish strategy reaches 95%.**
