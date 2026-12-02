# In-day day-nature check: loop log (development, Oct 2022-Dec 2024)

Made by `tools/intraday_loop.py`; plan `docs/INTRADAY_95_PLAN.md`. Each half-year is predicted by a model trained only on earlier days. The confidence level is the lowest one whose development calls are 95%+ right. 2025-26 not used here.

| Round | Level | Calls right | Days called | by 10:15 | by 11:15 | by 12:15 | by 13:15 | by 14:15 | by 15:15 | Avg call time |
|---|---|---|---|---|---|---|---|---|---|---|
| C0 move so far | 0.980 | **95.8%** | **73%** | 7% | 12% | 18% | 26% | 37% | 73% | 13:33 |
| C1 random-walk rest of day | 0.845 | **95.4%** | **62%** | 11% | 17% | 24% | 31% | 41% | 62% | 12:53 |
| C2 logistic, base | 0.885 | **95.2%** | **54%** | 9% | 15% | 19% | 26% | 35% | 54% | 12:59 |
| C3 logistic, + path | 0.900 | **95.0%** | **52%** | 9% | 14% | 19% | 26% | 34% | 52% | 12:54 |
| C4 logistic, + breadth | 0.915 | **95.8%** | **51%** | 7% | 11% | 16% | 22% | 32% | 51% | 13:10 |
| C5 logistic, + pre-open facts | 0.915 | **95.0%** | **52%** | 8% | 12% | 18% | 24% | 32% | 52% | 13:06 |
| C6 boosted trees, all | 0.980 | **95.2%** | **15%** | 1% | 2% | 4% | 5% | 8% | 15% | 13:34 |
| C7 mix: random walk + logistic | 0.885 | **95.0%** | **52%** | 8% | 13% | 19% | 26% | 35% | 52% | 12:59 |
| C8 mix: random walk + logistic + trees | 0.895 | **95.3%** | **51%** | 8% | 13% | 18% | 25% | 33% | 51% | 12:59 |
| C9 random walk, spread by time of day | 0.835 | **95.2%** | **63%** | 13% | 20% | 28% | 34% | 42% | 63% | 12:45 |
| C10 random walk by time + today's swing | 0.860 | **95.1%** | **62%** | 11% | 17% | 24% | 32% | 39% | 62% | 12:57 |

**Best development round: C0 move so far: 95.8% of calls right, calls on 73% of days, average call time 13:33.**

## Edge cases (days, share called, share of calls right)

| Round | close within 0.1% of the line | gap 1%+ | VIX above 20 | Monday | Tuesday | Thursday |
|---|---|---|---|---|---|---|
| C0 move so far | 128 / 20% / 64% | 13 / 85% / 100% | 18 / 67% / 92% | 106 / 58% / 97% | 110 / 58% / 92% | 111 / 59% / 97% |
| C1 random-walk rest of day | 128 / 13% / 59% | 13 / 85% / 100% | 18 / 50% / 89% | 106 / 47% / 96% | 110 / 46% / 94% | 111 / 53% / 93% |
| C2 logistic, base | 128 / 10% / 54% | 13 / 85% / 100% | 18 / 50% / 89% | 106 / 42% / 98% | 110 / 36% / 92% | 111 / 47% / 92% |
| C3 logistic, + path | 128 / 7% / 56% | 13 / 85% / 100% | 18 / 50% / 89% | 106 / 42% / 98% | 110 / 34% / 92% | 111 / 47% / 92% |
| C4 logistic, + breadth | 128 / 6% / 50% | 13 / 85% / 100% | 18 / 44% / 88% | 106 / 40% / 100% | 110 / 32% / 91% | 111 / 47% / 92% |
| C5 logistic, + pre-open facts | 128 / 9% / 58% | 13 / 85% / 100% | 18 / 67% / 75% | 106 / 43% / 93% | 110 / 32% / 91% | 111 / 45% / 96% |
| C6 boosted trees, all | 128 / 5% / 50% | 13 / 15% / 100% | 18 / 0% / - | 106 / 9% / 100% | 110 / 7% / 100% | 111 / 12% / 92% |
| C7 mix: random walk + logistic | 128 / 8% / 40% | 13 / 85% / 100% | 18 / 56% / 80% | 106 / 42% / 98% | 110 / 33% / 92% | 111 / 48% / 92% |
| C8 mix: random walk + logistic + trees | 128 / 8% / 50% | 13 / 85% / 100% | 18 / 50% / 89% | 106 / 42% / 98% | 110 / 30% / 91% | 111 / 46% / 92% |
| C9 random walk, spread by time of day | 128 / 13% / 59% | 13 / 85% / 100% | 18 / 61% / 91% | 106 / 47% / 98% | 110 / 51% / 93% | 111 / 55% / 92% |
| C10 random walk by time + today's swing | 128 / 10% / 38% | 13 / 85% / 100% | 18 / 56% / 90% | 106 / 44% / 98% | 110 / 49% / 91% | 111 / 55% / 93% |
