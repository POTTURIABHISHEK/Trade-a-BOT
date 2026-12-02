# not_clear

Strategies **detached from the tool** (owner, 1 Dec 2026: "do not attach a strategy that is unclear"). Nothing in the
tool reads this folder. They failed `tools/real_price_check.py` (real end-of-day option prices, held to expiry;
`docs/REAL_PRICE_CHECK.md`):

| Card | 2022-24 real prices | 2025-26 real prices |
|---|---|---|
| `nifty_bull_put_spread_2pct_800.toml` | 100% won, Rs +47,286 | 92.5% won, **Rs -11,278** |
| `nifty_bull_put_spread_2pct_800_s2.toml` | 86.6% won, Rs +49,686 | 86.1% won, **Rs -8,658** |
| `nifty_bear_call_spread_1_5pct_50.toml` | 88.4% won, **Rs -5,270** | 89.2% won, **Rs -1,178** |

A card comes back only if new evidence (live real prices) makes it pass, with `real_price_clear = true` set from that
evidence.
| `nifty_bear_call_spread_2pct_500.toml` | 89.5%, Rs +22,643 only with "next expiry + one at a time"; the other 3 variants lost (Rs -4,656 to -15,270; the 4 Jun 2024 election-day trade lost Rs -27,808) | 95.8%, Rs +19,308, worst -31,202 |

**Watch list** (`tools/situation_check.py`, `WATCH`): `nifty_bear_call_spread_2pct_500` is paper-recorded on bearish
days as **WATCH ONLY - not a situation, not a trade**, to gather live real-price evidence (owner, 1 Dec 2026).
| `nifty_bull_put_spread_1pct_800.toml` | climate test: 2018 (estimated) Rs -151,103 > best real year Rs +129,646 | detached 1 Dec 2026 |
