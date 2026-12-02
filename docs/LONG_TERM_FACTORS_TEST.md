# Long term technical factors: test result

Made by `long_term/test_technical_factors.py` on 2026-12-02 00:45. Rules fixed beforehand in `LONG_TERM_FACTORS_PLAN.md` section 7; nothing was changed after seeing this result.

Outcome = a share's change over the next year minus NIFTY's over the same dates, in points. "Beat" = share of shares ahead of NIFTY. Prices only (no dividends; NIFTY is a price index too).

As-of days: 2017: 2017-12-29, 2018: 2018-12-31, 2019: 2019-12-31, 2020: 2020-12-31, 2021: 2021-12-31, 2022: 2022-12-30, 2023: 2023-12-29.
Share-years tested: 5,450. Shares that stopped trading within the year (their last close used): 47.
Left out: too few factors known 304, untrusted break in the next year 76.

## Draft technical rule (5+ of 8 support, at most 1 against)

| Period | Passing shares | Passing median | All median | Passing beat | All beat | Years better | Result |
|---|---|---|---|---|---|---|---|
| Dev 2017-2020 | 639 | -8.1 | -15.4 | 40% | 36% | 3 of 4 (need 3) | FAIL |
| Final 2021-2023 | 1,202 | +7.5 | +4.6 | 57% | 54% | 2 of 3 (need 2) | FAIL |

**Overall: NOT PASSED.** The technical factors stay a readout only; no verdict uses them.

Checks: dev median yes, beat no, count yes, years yes; final median no, beat no, count yes, years yes

## Each year

| Year | Eligible | Eligible median | Passing | Passing median | Passing beat |
|---|---|---|---|---|---|
| 2017 | 724 | -33.0 | 275 | -21.6 | 21% |
| 2018 | 569 | -24.6 | 87 | -2.2 | 47% |
| 2019 | 471 | -3.1 | 131 | +5.6 | 56% |
| 2020 | 696 | +18.2 | 146 | +12.8 | 56% |
| 2021 | 912 | -5.7 | 226 | -9.9 | 35% |
| 2022 | 955 | +16.7 | 253 | +22.8 | 71% |
| 2023 | 1,123 | +4.8 | 723 | +10.6 | 59% |

## Each factor: median outcome by side

| Factor | Period | Supports (n) | Supports median | Against (n) | Against median | Gap |
|---|---|---|---|---|---|---|
| trend | dev | 1,600 | -7.4 | 697 | -27.3 | +20.0 |
| trend | final | 2,016 | +7.4 | 707 | -0.7 | +8.1 |
| momentum | dev | 1,024 | -11.9 | 1,212 | -17.6 | +5.7 |
| momentum | final | 1,752 | +6.7 | 950 | +0.2 | +6.4 |
| strength3 | dev | 245 | +10.3 | 701 | +10.0 | +0.4 |
| strength3 | final | 1,550 | +5.1 | 801 | +7.4 | -2.3 |
| fromHigh | dev | 1,325 | -7.9 | 308 | -34.9 | +26.9 |
| fromHigh | final | 1,674 | +6.8 | 182 | -0.0 | +6.8 |
| swing | dev | 525 | -11.1 | 691 | -2.8 | -8.3 |
| swing | final | 590 | +0.5 | 602 | +1.2 | -0.7 |
| fall3 | dev | 277 | -4.1 | 660 | +2.8 | -6.9 |
| fall3 | final | 350 | +3.3 | 806 | +9.5 | -6.2 |
| liquidity | dev | 1,311 | -11.6 | 0 | - | - |
| liquidity | final | 1,859 | +4.4 | 0 | - | - |
| restricted | dev | 2,397 | -15.3 | 63 | -32.1 | +16.9 |
| restricted | final | 2,785 | +5.2 | 205 | -7.1 | +12.2 |

A factor whose gap has the same sign and size in dev and final is consistent; this alone does not make it a buy rule.
