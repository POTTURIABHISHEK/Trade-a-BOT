# Long term: more money to the stronger picks?

Made by `long_term/weighting_test.py` on 03 Dec 2026 11:32. Plan and pass rule: `docs/LONG_TERM_FACTORS_PLAN.md` section 14 (fixed before the run). Research only: not a suggestion to buy or sell.

Rule: ramom top 10, skip yearly swing over 60%, hold 6 months, 0.3% cost each way. Only the split of the money between the picks of one month-end changes (each weight 0.5x to 2x).

## Result

**Passed: SCORE, RANK, TOP3** A version passes only if in both periods its ROI a year is at least 1 point higher than EQUAL and its worst fall at most 3 points deeper.

## 2017-12 to 2022-12 (build)

| Version | ROI a year | vs EQUAL | Worst fall | Trades | Won | Passes here |
|---|---|---|---|---|---|---|
| EQUAL | +23.7% | - | -39.7% | 100 | 55% | - |
| SCORE | +28.2% | +4.5% | -37.1% | 100 | 55% | yes |
| RANK | +25.1% | +1.3% | -36.6% | 100 | 55% | yes |
| TOP3 | +25.2% | +1.5% | -36.4% | 100 | 55% | yes |
| CALM | +22.6% | -1.1% | -36.4% | 100 | 55% | no |

## 2022-12 to 2026-12 (final check)

| Version | ROI a year | vs EQUAL | Worst fall | Trades | Won | Passes here |
|---|---|---|---|---|---|---|
| EQUAL | +23.5% | - | -33.6% | 72 | 53% | - |
| SCORE | +24.9% | +1.4% | -33.0% | 72 | 53% | yes |
| RANK | +26.4% | +2.9% | -31.9% | 72 | 53% | yes |
| TOP3 | +27.6% | +4.0% | -33.0% | 72 | 53% | yes |
| CALM | +21.1% | -2.5% | -34.1% | 72 | 53% | no |

## Did a higher rank do better? (EQUAL trades, by the pick's place at its month-end)

| Period | Ranks 1-3 | Ranks 4-6 | Ranks 7-10 |
|---|---|---|---|
| 2017-12 to 2022-12 (build) | +14.6% avg, 56% won (32) | +9.9% avg, 53% won (30) | +16.6% avg, 55% won (38) |
| 2022-12 to 2026-12 (final check) | +24.9% avg, 64% won (22) | -0.3% avg, 50% won (22) | +9.7% avg, 46% won (28) |

Ranks count only among the slots filled at that month-end (after the first month, usually a few). Empty slots earn 5% a year in the backtest; the paper record counts them at 0%.

## Year by year (one run from 2017-12; added after the run to show how steady the gain is)

| Version | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Years ahead of EQUAL |
|---|---|---|---|---|---|---|---|---|---|---|
| EQUAL | -15.4% | +12.0% | +65.3% | +88.0% | +0.2% | +80.6% | +26.4% | -8.7% | +26.1% | - |
| SCORE | -7.0% | +11.8% | +92.6% | +79.4% | -1.7% | +85.6% | +31.1% | -9.1% | +23.5% | 4 of 9 |
| RANK | -10.6% | +13.3% | +80.9% | +78.0% | -4.5% | +85.9% | +39.5% | -9.5% | +20.0% | 5 of 9 |
| TOP3 | -10.6% | +12.2% | +83.5% | +75.5% | -2.8% | +95.1% | +43.0% | -12.5% | +20.1% | 5 of 9 |
| CALM | -15.2% | +12.7% | +54.7% | +86.3% | +2.3% | +69.2% | +25.5% | -10.7% | +26.7% | 4 of 9 |

The weighted versions gain in strong momentum years (2020, 2023, 2024), when the top picks run the most, and lag in about as many years as they lead, including 2025 and 2026. The pass rule was met, but the gain comes from a few strong years, not every year.
