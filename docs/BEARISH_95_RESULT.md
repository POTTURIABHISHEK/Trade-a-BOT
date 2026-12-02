# Bearish-day strategy: result

Made by `tools/bearish_loop.py`; plan `docs/BEARISH_95_PLAN.md`; development log `docs/BEARISH_95_LOOP_LOG.md`.
Each family's setting was chosen on development only (pass first, then highest win rate among profitable, then profit) and scored **once** on Jan 2025-26 Nov 2026. **Option entry prices are estimates**; lot 65.

| Family | Setting (round) | Part | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 | Most open at once | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | bear call spread 0.75% above, 200 pts, E1 (F7 expiry within 2 days and VIX 18 or less) | development | 51 | 92.2% | 13,554 | 903 | -7,224 | -12,252 | 4 | 3 | no |
| A | bear call spread 0.75% above, 200 pts, E1 (F7 expiry within 2 days and VIX 18 or less) | 2025-26 | 51 | 84.3% | -2,584 | 1,205 | -6,800 | -11,365 | 7 | 2 | no |
| A | same, volatility x0.8 | 2025-26 | 49 | 81.6% | -26,973 | 787 | -6,494 | -11,957 | 7 |  | no |
| A | same, volatility x1.2 | 2025-26 | 57 | 77.2% | 19,370 | 1,609 | -3,955 | -10,872 | 7 |  | no |
| A | same, 2 points per fill | 2025-26 | 50 | 84.0% | -9,047 | 1,103 | -6,920 | -11,495 | 7 |  | no |
| B | naked call 2.0% above, E1 (F1 every bearish call) | development | 56 | 96.4% | 34,763 | 827 | -4,935 | -8,180 | 2 | 2 | YES |
| B | naked call 2.0% above, E1 (F1 every bearish call) | 2025-26 | 106 | 94.3% | 18,923 | 1,250 | -17,677 | -50,228 | 4 | 4 | no |
| B | same, volatility x0.8 | 2025-26 | 87 | 95.4% | -59,971 | 634 | -28,157 | -51,540 | 4 |  | no |
| B | same, volatility x1.2 | 2025-26 | 113 | 94.7% | 125,236 | 2,089 | -16,386 | -48,618 | 4 |  | no |
| B | same, 2 points per fill | 2025-26 | 98 | 94.9% | 12,422 | 1,277 | -21,263 | -50,293 | 4 |  | no |
| C | short weakest share, target 1.0%, stop none (F2 expiry within 2 trading days) | development | 68 | 52.9% | 2,619 | 340 | -300 | -1,711 | 8 | 1 | no |
| C | short weakest share, target 1.0%, stop none (F2 expiry within 2 trading days) | 2025-26 | 92 | 47.8% | -4,461 | 327 | -393 | -1,833 | 22 | 1 | no |

## Control: what does the bearish call add?

| Family | Setting (round) | Part | Trades | Won | Net Rs | Avg win | Avg loss | Worst | Losses over Rs 300 | Most open at once | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | bear call spread 0.75% above, 200 pts, E1, every day at 13:00, no call | dev | 375 | 73.1% | -65,492 | 1,458 | -4,603 | -12,315 | 70 |  | no |
| A | bear call spread 0.75% above, 200 pts, E1, every day at 13:00, no call | final | 419 | 77.1% | -34,178 | 1,589 | -5,702 | -12,773 | 72 |  | no |
| B | naked call 2.0% above, E1, every day at 13:00, no call | dev | 279 | 95.7% | 133,138 | 686 | -4,168 | -17,291 | 8 |  | YES |
| B | naked call 2.0% above, E1, every day at 13:00, no call | final | 312 | 92.9% | 16,046 | 929 | -11,516 | -43,944 | 17 |  | no |

## Limits

- Option entry (and same-day exit) prices are Black-Scholes estimates calibrated on 2022-24 real call closes (median error about zero then; 2025-26 real calls were 1-10 points higher, so sold premium may be understated; 3%+ above NIFTY the estimate was about 1.3 points too high in 2022-24).
- Held positions settle at NIFTY's close on expiry (exact); early exits use real end-of-day call closes.
- Lot 65 for all years. Option margin is not modelled; naked calls need far more than Rs 60,000.
- Calls come from a 48-share NIFTY copy; live calls use the real index. Share shorts are intraday only (MIS).

## Verdict (1 Dec 2026)

- **95% won + profit in 2025-26: NOT reached by any family.** The loop stopped by the plan's rule (F1 passed
  development: naked call 2% above, held to expiry, 96.4% won on 56 trades).
- Naked call 2% above, 2025-26 (scored once): **94.3% won**, Rs +18,923, but the worst trade was **Rs -50,228**
  (one loss wipes out about 40 wins); with premiums 20% lower it loses Rs -59,971. Up to 4 open at once; margin far
  above Rs 60,000.
- Bear call spread (affordable, loss capped): best 84.3% won and Rs -2,584 in 2025-26. **Fails.**
- Short-selling one share after the call: 47.8% won, Rs -4,461. **Fails.**
- **Does the bearish call matter?** The same naked call entered at 13:00 on every day won 95.7% (dev) / 92.9% (final),
  so the call adds about 1 point. As on the bullish side, the high win rate comes from selling far out-of-the-money
  options, not from the bearish call. For the spread, the call does help (73-77% every day vs 84-92% with the call),
  but not enough.
- Bearish calls were less sure than bullish (91% right vs 96% in 2025-26), and the market's up-drift makes calls the
  riskier side to sell: worst naked-call loss Rs -50,228 vs Rs -23,828 for the bullish naked put.
- 2025-26 is now spent for the bearish question; any further tuning would have to be judged on new days
  (paper record from Dec 2026), not on 2025-26 again.
