# Monthly results of the attached situations (REAL prices, 2022 - Nov 2026)

Made by `tools/situation_roi.py`. Same trades as `docs/SITUATION_FREQUENCY.md`. Profit is booked in the
month the trade settles. Spreads tie up wing x 65 (the most they can lose). **Naked puts: an ASSUMED
Rs 150,000 margin per lot** (not from our data; check the broker). Paper only.

## Whole tool (with the two naked puts)

- Trades: 1868; won 96.0%; net Rs 1,311,144 over 59 months.
- Capital tied up at once: most **Rs 1,388,500**, 90th percentile Rs 853,500, median Rs 449,500.
- Profit per month: average **Rs 22,223**, median Rs 18,149, best Rs 157,986, worst Rs -114,668.
- Months with a profit: **49 of 59 (83%)**; losing months: 10.
- ROI per month on the most capital (Rs 1,388,500): average **1.60%**, worst -8.26%; per year about **19.2%**.
- ROI per month on the 90th-percentile capital (Rs 853,500): average 2.60%; per year about 31.2%.

| Year | Profit Rs | Losing months | ROI on most capital |
|---|---|---|---|
| 2022 | 468,781 | 1 of 12 | 33.8% |
| 2023 | 96,249 | 4 of 12 | 6.9% |
| 2024 | 264,633 | 2 of 12 | 19.1% |
| 2025 | 324,070 | 0 of 12 | 23.3% |
| 2026 | 157,412 | 3 of 11 | 11.3% |

Worst 5 months: 2026-03 Rs -114,668, 2022-01 Rs -51,160, 2024-12 Rs -38,373, 2026-09 Rs -33,576, 2026-05 Rs -32,669

## Spreads only (no naked puts: every loss capped)

- Trades: 1239; won 96.8%; net Rs 727,846 over 59 months.
- Capital tied up at once: most **Rs 442,000**, 90th percentile Rs 292,500, median Rs 175,500.
- Profit per month: average **Rs 12,336**, median Rs 9,509, best Rs 74,594, worst Rs -64,574.
- Months with a profit: **51 of 59 (86%)**; losing months: 8.
- ROI per month on the most capital (Rs 442,000): average **2.79%**, worst -14.61%; per year about **33.5%**.
- ROI per month on the 90th-percentile capital (Rs 292,500): average 4.22%; per year about 50.6%.

| Year | Profit Rs | Losing months | ROI on most capital |
|---|---|---|---|
| 2022 | 209,979 | 2 of 12 | 47.5% |
| 2023 | 27,798 | 3 of 12 | 6.3% |
| 2024 | 170,480 | 1 of 12 | 38.6% |
| 2025 | 158,387 | 1 of 12 | 35.8% |
| 2026 | 161,202 | 1 of 11 | 36.5% |

Worst 5 months: 2022-01 Rs -64,574, 2026-03 Rs -25,983, 2022-02 Rs -17,017, 2023-07 Rs -14,695, 2023-10 Rs -6,671

