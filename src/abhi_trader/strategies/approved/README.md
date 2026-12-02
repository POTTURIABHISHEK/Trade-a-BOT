# approved

One `.toml` rule card per strategy. Fields are listed in `../strategy_registry.py`. A card is used for money only if
its status is "approved", you approved it, and it has not changed since. Any other card is listed as not usable.

**Attached to the situation check only when clear** (owner, 1 Dec 2026): an option card must have
`real_price_clear = true` from `tools/real_price_check.py` (real prices, profit in 2022-24 and 2025-26, also at 2 points
per fill) and must not be paused or removed. Cards that failed are in `../not_clear/` and are never read.

| Card | Status | Real-price check (2022-24 / 2025-26) | Note |
|---|---|---|---|
| `nifty_put_sell_2pct.toml` | **paper** (owner, 1 Dec 2026), not approved for money | 98.2%, Rs +83,109 / 96.8%, Rs +61,882 | Attached for bullish days. No loss limit (worst Rs -25,449); breaks Rs 300 per trade; margin far above Rs 60,000. |
| `nifty_put_sell_1pct.toml` | tested, not approved | 94.6%, Rs +134,384 / 91.2%, Rs +132,779 | Bullish, entry 15:00-15:25, no expiry-day entry. No loss limit (worst Rs -39,317). `docs/SITUATIONS_REAL_RESULT.md`. |
| `nifty_quiet_up_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 95.3%, Rs +20,652, PF 1.35 | QUIET UP day (+0.11% to +0.39% at 15:05, any in-day call); put spread 3% / 400 (was 500 until 2 Dec 2026, round W1) on the expiry after next; loss capped at Rs 31,500 (worst Rs -31,342). Thin edge. `docs/CLIMATE_TEST_RESULT.md` round 7. |
| `nifty_narrow_range_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 97.3%, Rs +28,614, PF 1.91 | Day range under 0.6% at 15:05; same trade as quiet up. Round 8. |
| `nifty_rise_streak_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 96.3%, Rs +69,120, PF 3.23 | Up today after 2+ up closes; same trade as quiet up. Round 8. |
| `nifty_midcap_leads_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 82 trades, 92.7%, Rs +110,488, PF 2.74 | Midcap 100 move >= NIFTY's + 0.5. Trade A. Round 9. |
| `nifty_bank_leads_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 88 trades, 95.5%, Rs +125,736, PF 3.11 | Bank move >= NIFTY's + 0.5. Trade A. Round 9. |
| `nifty_3_days_to_expiry_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 164 trades, 97.6%, Rs +26,075, PF 1.54 | 3 trading days to the nearest expiry. Trade B. Round 10. |
| `nifty_monday_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 115 trades, 99.1%, Rs +32,270, PF 2.29 | Monday. Trade B. Round 10. |
| `nifty_uptrend_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 195 trades, 98.5%, Rs +45,814, PF 3.98 | Previous close above 50- and 200-day averages. Trade B. Round 11. |
| `nifty_vix_12_16_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 195 trades, 99.0%, Rs +38,497, PF 5.11 | Previous VIX 12-16. Trade B. Round 11. |
| `nifty_many_at_high_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 58 trades, 96.6%, Rs +78,210, PF 2.74 | Half the 48 large shares within 0.5% of their high. Trade A. Round 13. |
| `nifty_vix_5day_fall_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 48 trades, 97.9%, Rs +68,493, PF 3.31 | VIX 10%+ below 5 days before. Trade A. Round 14. |
| `nifty_monthly_expiry_week_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 104 trades, 97.1%, Rs +212,807, PF 12.12 | Nearest expiry is the month's last. Trade A. Round 16. |
| `nifty_it_up_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 96 trades, 97.9%, Rs +38,615, PF 4.23 | Nifty IT up 1%+. Trade B. Round 17. |
| `nifty_bearish_many_at_low_call_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 83 trades, 91.6%, Rs +48,841, PF 2.26 | BEARISH day + half the 48 large shares at their low: call spread 3% / 400, expiry after next (trade C). Round 18. |
| `nifty_first_fall_put_spread_3pct_400.toml` | tested, not approved | 2022 - Nov 2026 real: 35 trades, 100%, Rs +21,778 | BEARISH day after 2+ up closes. Trade B. Round 19. |
| `nifty_leftover_mild_down_call_spread_1pct_400.toml` | tested, not approved | 2025-26 real (final): 34 trades, 94.1%, Rs +12,610, PF 1.84 | Mild down day (-0.11% to -0.39%) when no other situation gives a trade: call spread 1% / 400, nearest expiry (trade D). Round 28a, developed on real 2022-24 prices. Luck 57% (weak). |
| `nifty_expiry_day_uptrend_call_spread_3pct_400.toml` | tested, not approved | 2025-26 real: 25 trades, 96.0%, Rs +7,256, worst -301 | ON an expiry day, uptrend: call spread 3% / 400, next expiry after today (trade E). Round 28b. |
| `nifty_leftover_narrow_range_iron_condor_put_1_5pct_300.toml` + `..._call_2_5pct_300.toml` | tested, not approved | 2025-26 real: 25 trades, 96.0%, Rs +5,340, PF 3.60 | Leftover narrow-range day (under 0.8%): iron condor = BOTH half-cards or none (trade F). Round 29a. Luck 57% (weak). |
| `nifty_leftover_calm_put_spread_4_5pct_400_third.toml` | tested, not approved | 2025-26 real: 26 trades, 100%, Rs +7,266 | Leftover calm day (+-0.39%): put spread 4.5% / 400, THIRD expiry (trade G). Round 30a. Luck 63% (weak). |
| `nifty_leftover_low_vix_put_spread_4pct_400_third.toml` | tested, not approved | 2025-26 real: 26 trades, 100%, Rs +8,441 | Leftover day, previous VIX under 13: put spread 4% / 400, THIRD expiry (trade H). Round 30a. Luck 45% (weak). |
| `nifty_expiry_day_after_up_put_spread_4_5pct_400.toml` | tested, not approved | 2025-26 real: 33 trades, 97.0%, Rs +14,366, PF 3.17 | Leftover expiry day after an up day: put spread 4.5% / 400 on the expiry after next (trade I). Round 30b. |
| `nifty_expiry_day_after_down_call_spread_3pct_400.toml` | tested, not approved | 2025-26 real: 24 trades, 91.7%, Rs +12,365, PF 6.53 | Leftover expiry day after a down day: call spread 3% / 400, next expiry (trade E). Round 30b. |
| `nifty_call_sell_2pct.toml` | **paused** | 91.4%, Rs +6,587 / 96.4%, Rs +62,225 | Clear on profit, but no loss limit (worst Rs -38,114) against the owner's Rs 5,000 bearish cap, so not attached. |

`tools/situation_check.py` (Live Day Check option 8, scored with option 9) checks the attached situations against
today's in-day call (option 6, kept separate) and keeps a **paper** record. It places no order.

Trade A = put spread 3% / 500, expiry after next; trade B = put spread 3% / 400, nearest expiry. Several fitting
situations with the same trade are ONE trade. Trades D-I and the leftover rule ("no other situation gives a trade today"): rounds 28-30. Details: `docs/CLIMATE_TEST_RESULT.md`. Coverage: `docs/SITUATION_FREQUENCY.md` (92% of days, 2022 - Nov 2026).
