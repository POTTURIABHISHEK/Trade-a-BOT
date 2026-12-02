# In-day day-nature check: final result, Jan 2025 to 26 Nov 2026 (scored once)

Round **C0 move so far**, confidence level 0.980 (chosen on development only). Plan: `docs/INTRADAY_95_PLAN.md`.

- Days: 470. Calls made: 369 (**79% of days**). Calls right: **93.0%**.
- Average call time: 13:02.
- Days called by: 10:15 14%, 11:15 20%, 12:15 28%, 13:15 37%, 14:15 47%, 15:15 79%.

**Pass (95%+ right, 30%+ of days called): NO.**

| Call | Calls | Right |
|---|---|---|
| bearish | 149 | 91% |
| sideways | 64 | 91% |
| bullish | 156 | 96% |

| Edge case | Days | Called | Calls right |
|---|---|---|---|
| close within 0.1% of the line | 85 | 33% | 71% |
| gap 1%+ | 31 | 100% | 94% |
| VIX above 20 | 25 | 100% | 96% |
| Monday | 95 | 82% | 95% |
| Tuesday | 93 | 75% | 97% |
| Thursday | 93 | 77% | 92% |

## Limits

- Intraday NIFTY is a copy from 48 large shares (label matches NIFTY on 92% of days); live use should read the real index.
- 2025-26 was used once before, for the pre-open question; this is its first use for the in-day question.
- A right day-nature call does not mean a trade from the call time wins: see the Part C result.
