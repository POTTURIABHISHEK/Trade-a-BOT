# Index gap fill

Made by `tools/fill_index_gaps.py` on 2026-12-01 00:36. Gaps were **filled**.

Source: CSV files downloaded in the owner's browser (Claude in Chrome, owner approved, 1 Dec 2026) from NSE's Historical Index Data / Historical VIX pages. Only missing weekday NSE days were added; existing rows were not changed. Weekend special sessions are not required (owner decision, 1 Dec 2026). Volume of added rows is 0 (index volume is not used).

## NIFTY

- Source files: NIFTY 50-01-12-2017-to-31-01-2018.csv (sha256 2da1db8627744465), NIFTY 50-01-12-2018-to-30-04-2019.csv (sha256 ddd7e6d28a35c63f)
- Agreement check: 139 shared days, largest close difference 0.000% (limit 0.5%)
- Added: 4 (2018-01-01, 2019-01-01, 2019-02-13, 2019-03-29)
- Still missing: 0 (none)
- Broken rows in the download, not used: 0

## INDIA_VIX

- Source files: hist_india_vix_-01-02-2019-to-30-04-2019.csv (sha256 f171392a0a8bd9af), hist_india_vix_-01-12-2019-to-30-11-2020.csv (sha256 e420a24127aaff46), hist_india_vix_-01-12-2020-to-31-07-2021.csv (sha256 06014dee3e37dd64), hist_india_vix_-01-12-2022-to-31-01-2023.csv (sha256 9bc2b89691bb852b), hist_india_vix_-01-12-2023-to-29-02-2024.csv (sha256 716d31b46ea24600), hist_india_vix_-01-12-2024-to-31-01-2025.csv (sha256 1e92048135f14397), hist_india_vix_-01-12-2025-to-31-01-2026.csv (sha256 5c78699e76c6407f)
- Agreement check: 643 shared days, largest close difference 0.047% (limit 0.5%)
- Added: 18 (2019-02-13, 2019-03-29, 2020-01-01, 2021-01-01, 2021-01-22, 2021-02-15, 2021-02-17, 2021-05-05, 2021-05-11, 2021-05-20, 2021-05-25, 2021-05-31, 2021-07-05, 2022-12-26, 2024-01-01, 2024-02-19, 2025-01-01, 2026-01-01)
- Still missing: 0 (none)
- Broken rows in the download, not used: 2
  - hist_india_vix_-01-12-2020-to-31-07-2021.csv line 53: 2021-02-12 (0.0, 0.0, 0.0, 23.045)
  - hist_india_vix_-01-12-2020-to-31-07-2021.csv line 83: 2021-03-30 (0.0, 0.0, 0.0, 20.65)
