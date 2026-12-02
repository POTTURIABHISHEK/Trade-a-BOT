# Real-price check of the attached strategies

Made by `tools/real_price_check.py`. Entry at the call day's **real end-of-day option closes** (strike set from NIFTY's close, 1 point worse per leg), held to expiry, settled exactly. Card settings unchanged. No estimated price anywhere. Calls on an expiry day are skipped (no time left at the close).

**Clear rule:** profit in BOTH periods with real prices, and still a profit at 2 points per fill in both.

| Strategy | Period | Trades | Won | Net Rs | Avg win | Avg loss | Worst | 2 pts/fill net | No real price |
|---|---|---|---|---|---|---|---|---|---|
| nifty_put_sell_2pct | 2022-24 | 111 | 98.2% | 83,109 | 864 | -5,559 | -11,115 | 76,094 | 0 |
| nifty_put_sell_2pct | 2025-26 | 125 | 96.8% | 61,882 | 1,194 | -20,646 | -25,449 | 53,781 | 0 |
| nifty_put_sell_1pct | 2022-24 | 111 | 94.6% | 134,384 | 1,850 | -9,970 | -22,879 | 127,179 | 0 |
| nifty_put_sell_1pct | 2025-26 | 125 | 91.2% | 132,779 | 2,690 | -15,807 | -39,317 | 124,666 | 0 |
| nifty_bull_put_spread_1pct_800 | 2022-24 | 111 | 92.8% | 97,272 | 1,562 | -7,949 | -23,239 | 82,849 | 0 |
| nifty_bull_put_spread_1pct_800 | 2025-26 | 125 | 91.2% | 70,170 | 2,225 | -16,681 | -39,823 | 53,928 | 0 |
| nifty_bull_put_spread_2pct_800 | 2022-24 | 38 | 100.0% | 47,286 | 1,244 | 0 | 307 | 39,903 | 0 |
| nifty_bull_put_spread_2pct_800 | 2025-26 | 53 | 92.5% | -11,278 | 1,542 | -21,710 | -25,828 | -4,387 | 0 |
| nifty_bull_put_spread_2pct_800_s2 | 2022-24 | 67 | 86.6% | 49,686 | 866 | -59 | -98 | 41,643 | 0 |
| nifty_bull_put_spread_2pct_800_s2 | 2025-26 | 79 | 86.1% | -8,658 | 1,153 | -7,914 | -25,828 | -18,711 | 0 |
| nifty_bear_call_spread_1_5pct_50 | 2022-24 | 43 | 88.4% | -5,270 | 209 | -2,644 | -3,153 | -5,231 | 0 |
| nifty_bear_call_spread_1_5pct_50 | 2025-26 | 93 | 89.2% | -1,178 | 274 | -2,391 | -3,054 | -11,587 | 0 |
| nifty_bear_call_spread_2pct_500 | 2022-24 | 35 | 88.6% | -15,270 | 600 | -8,470 | -27,808 | -19,333 | 0 |
| nifty_bear_call_spread_2pct_500 | 2025-26 | 68 | 95.6% | 1,513 | 1,013 | -21,443 | -31,202 | -6,850 | 0 |
| nifty_call_sell_2pct | 2022-24 | 70 | 91.4% | 6,587 | 545 | -4,721 | -22,890 | 2,660 | 0 |
| nifty_call_sell_2pct | 2025-26 | 111 | 96.4% | 62,225 | 1,281 | -18,716 | -38,114 | 55,183 | 0 |

## Verdict

- `nifty_put_sell_2pct`: **CLEAR**
- `nifty_put_sell_1pct`: **CLEAR**
- `nifty_bull_put_spread_1pct_800`: **CLEAR**
- `nifty_bull_put_spread_2pct_800`: **NOT CLEAR**
- `nifty_bull_put_spread_2pct_800_s2`: **NOT CLEAR**
- `nifty_bear_call_spread_1_5pct_50`: **NOT CLEAR**
- `nifty_bear_call_spread_2pct_500`: **NOT CLEAR**
- `nifty_call_sell_2pct`: **CLEAR**
