# F&O on end-of-day prices: result, 2022 to 2024

Plan and rules: `FNO_DAILY_TEST_PLAN.md`, written before this result. Research only.

**1 of 54 versions passed** the profit marks. Passing does not mean it can be traded: see the last two columns and the limits below.
Money is for one lot of today's size, shown against Rs 60,000. Months are the months trades ended.

## Notes added after seeing the result (no rule was changed)
- **V2, the one pass:** 152 winners and 1 loser. The loss (27 Sep to 3 Oct 2024) was Rs 5,920, and it is the whole "largest fall", just Rs 80 inside the Rs 6,000 mark. A usual win is about Rs 300. Before costs, one trade was down Rs 7,904 at a day's close while still open (entry of 2 Aug 2024). The loss is not limited, the rough money needed is about Rs 1.24 lakh (3-year profit about 43% of that, not of Rs 60,000), and the old rule was made with this data visible.
- **BANKNIFTY grid:** weekly BANKNIFTY options are reported to have ended in November 2024, so those weekly rows cannot be repeated today. Their ROI is against Rs 60,000 although they need much more.
- Expiry weekdays and lot sizes have changed since the test years.

## Named strategies

| Version | Trades | Win rate | ROI 2022 | ROI 2023 | ROI 2024 | ROI all | ROI at 2 points | ROI with Rs 0 brokerage | Average month | Winning months | Largest fall | Worst trade | Without best 5% | Passed | Money fit | Worst possible loss, one lot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY: iron condor | 154 | 75% | +22.8% | -36.2% | +14.8% | +1.5% | -65.2% | +13.6% | +0.0% | 21 of 36 | Rs 45,528 | Rs -24,593 | -104.2% | no | price fits | Rs 17,885 |
| NIFTY: short strangle | 154 | 77% | +127.7% | +15.6% | +135.7% | +278.9% | +245.6% | +285.0% | +7.7% | 26 of 36 | Rs 41,870 | Rs -37,693 | +84.3% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: long straddle | 154 | 36% | -166.3% | -17.2% | -216.3% | -399.8% | -433.2% | -393.8% | -11.1% | 15 of 36 | Rs 311,159 | Rs -38,546 | -823.2% | no | price fits | Rs 16,910 |
| NIFTY: direction buy | 154 | 40% | +47.6% | +186.0% | -94.3% | +139.3% | +122.6% | +142.3% | +3.9% | 18 of 36 | Rs 119,576 | Rs -16,207 | -332.5% | no | price fits | Rs 8,869 |
| NIFTY: V2 | 153 | 99% | +34.4% | +23.1% | +30.7% | +88.1% | +60.3% | +94.1% | +2.4% | 35 of 36 | Rs 5,920 | Rs -5,920 | +69.2% | **yes** | **no**: about Rs 123,807 needed | no limit |
| NIFTY: V3 | 131 | 85% | -12.9% | +13.3% | +40.6% | +41.0% | -15.4% | +51.3% | +1.1% | 25 of 36 | Rs 24,803 | Rs -18,831 | +4.1% | no | price fits | Rs 12,422 |

## Selling grid: 8 highest profits (picked AFTER seeing results, so flattering)

| Version | Trades | Win rate | ROI 2022 | ROI 2023 | ROI 2024 | ROI all | ROI at 2 points | ROI with Rs 0 brokerage | Average month | Winning months | Largest fall | Worst trade | Without best 5% | Passed | Money fit | Worst possible loss, one lot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BANKNIFTY: sell 1.5% away, hold, every week | 147 | 78% | +290.4% | +92.9% | +264.7% | +648.1% | +633.4% | +653.8% | +18.0% | 26 of 36 | Rs 43,980 | Rs -36,377 | +393.2% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.0% away, stop 3x, every week | 147 | 69% | +326.8% | +105.4% | +211.7% | +643.9% | +628.6% | +649.9% | +17.9% | 25 of 36 | Rs 58,994 | Rs -38,269 | +341.5% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.0% away, hold, every week | 147 | 69% | +326.8% | +82.1% | +224.1% | +633.1% | +618.5% | +638.9% | +17.6% | 26 of 36 | Rs 61,430 | Rs -38,856 | +330.8% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 2.0% away, hold, every week | 147 | 86% | +255.1% | +78.4% | +287.6% | +621.2% | +606.5% | +627.0% | +17.3% | 27 of 36 | Rs 37,398 | Rs -33,780 | +404.9% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.5% away, stop 2x, every week | 147 | 74% | +284.1% | +143.0% | +185.9% | +613.0% | +596.3% | +619.6% | +17.0% | 26 of 36 | Rs 62,703 | Rs -36,377 | +358.1% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.5% away, stop 3x, every week | 147 | 77% | +253.6% | +113.1% | +236.3% | +603.1% | +587.6% | +609.2% | +16.8% | 26 of 36 | Rs 62,703 | Rs -36,377 | +348.2% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.0% away, stop 2x, every week | 147 | 67% | +276.5% | +149.9% | +148.1% | +574.4% | +557.8% | +581.0% | +16.0% | 24 of 36 | Rs 68,773 | Rs -38,269 | +272.1% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 2.0% away, stop 3x, every week | 147 | 84% | +227.3% | +75.2% | +254.8% | +557.3% | +541.7% | +563.4% | +15.5% | 25 of 36 | Rs 58,318 | Rs -33,780 | +340.9% | no | **no**: about Rs 131,051 needed | no limit |

## Versions that passed the profit marks

| Version | Trades | Win rate | ROI 2022 | ROI 2023 | ROI 2024 | ROI all | ROI at 2 points | ROI with Rs 0 brokerage | Average month | Winning months | Largest fall | Worst trade | Without best 5% | Passed | Money fit | Worst possible loss, one lot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY: V2 | 153 | 99% | +34.4% | +23.1% | +30.7% | +88.1% | +60.3% | +94.1% | +2.4% | 35 of 36 | Rs 5,920 | Rs -5,920 | +69.2% | **yes** | **no**: about Rs 123,807 needed | no limit |

## Every selling grid version

| Version | Trades | Win rate | ROI 2022 | ROI 2023 | ROI 2024 | ROI all | ROI at 2 points | ROI with Rs 0 brokerage | Average month | Winning months | Largest fall | Worst trade | Without best 5% | Passed | Money fit | Worst possible loss, one lot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY: sell 1.0% away, hold, every week | 154 | 72% | +129.4% | +12.8% | +138.7% | +281.0% | +247.7% | +287.0% | +7.8% | 23 of 36 | Rs 52,380 | Rs -40,080 | +43.0% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 1.0% away, hold, high VIX only | 77 | 71% | +84.1% | -30.2% | +247.1% | +301.1% | +284.4% | +304.1% | +8.4% | 16 of 36 | Rs 40,080 | Rs -40,080 | +152.7% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 1.0% away, stop 2x, every week | 154 | 69% | +99.0% | +75.2% | +127.0% | +301.2% | +264.4% | +307.9% | +8.4% | 23 of 36 | Rs 76,669 | Rs -40,080 | +63.2% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 1.0% away, stop 2x, high VIX only | 77 | 66% | +45.1% | -14.0% | +196.8% | +227.8% | +209.2% | +231.2% | +6.3% | 15 of 36 | Rs 64,334 | Rs -40,080 | +79.4% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 1.0% away, stop 3x, every week | 154 | 72% | +129.4% | +43.5% | +153.8% | +326.8% | +291.7% | +333.2% | +9.1% | 22 of 36 | Rs 50,085 | Rs -40,080 | +88.8% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 1.0% away, stop 3x, high VIX only | 77 | 71% | +84.1% | -28.0% | +238.3% | +294.4% | +277.1% | +297.6% | +8.2% | 16 of 36 | Rs 40,080 | Rs -40,080 | +146.0% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 1.5% away, hold, every week | 154 | 77% | +127.7% | +15.6% | +135.7% | +278.9% | +245.6% | +285.0% | +7.7% | 26 of 36 | Rs 41,870 | Rs -37,693 | +84.3% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 1.5% away, hold, high VIX only | 77 | 74% | +89.7% | -21.7% | +209.6% | +277.6% | +260.9% | +280.6% | +7.7% | 18 of 36 | Rs 37,693 | Rs -37,693 | +151.7% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 1.5% away, stop 2x, every week | 154 | 75% | +98.2% | +63.7% | +190.1% | +352.1% | +314.9% | +358.8% | +9.8% | 28 of 36 | Rs 65,669 | Rs -37,693 | +157.5% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 1.5% away, stop 2x, high VIX only | 77 | 70% | +64.9% | -8.0% | +186.2% | +243.1% | +224.7% | +246.4% | +6.8% | 17 of 36 | Rs 57,061 | Rs -37,693 | +117.2% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 1.5% away, stop 3x, every week | 154 | 77% | +101.1% | +56.4% | +143.1% | +300.7% | +265.2% | +307.1% | +8.4% | 25 of 36 | Rs 63,070 | Rs -37,693 | +106.1% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 1.5% away, stop 3x, high VIX only | 77 | 73% | +54.3% | -8.0% | +194.5% | +240.8% | +223.3% | +244.0% | +6.7% | 17 of 36 | Rs 54,462 | Rs -37,693 | +114.9% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 2.0% away, hold, every week | 154 | 86% | +125.0% | +21.8% | +137.3% | +284.1% | +250.8% | +290.1% | +7.9% | 28 of 36 | Rs 34,271 | Rs -34,271 | +119.9% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 2.0% away, hold, high VIX only | 77 | 83% | +88.6% | -9.9% | +191.8% | +270.5% | +253.9% | +273.6% | +7.5% | 19 of 36 | Rs 34,271 | Rs -34,271 | +157.6% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 2.0% away, stop 2x, every week | 154 | 82% | +103.6% | +52.8% | +154.1% | +310.6% | +273.2% | +317.4% | +8.6% | 30 of 36 | Rs 49,497 | Rs -34,271 | +146.4% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 2.0% away, stop 2x, high VIX only | 77 | 78% | +69.9% | -0.3% | +153.4% | +223.1% | +204.5% | +226.5% | +6.2% | 19 of 36 | Rs 47,068 | Rs -34,271 | +110.2% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 2.0% away, stop 3x, every week | 154 | 86% | +96.1% | +51.8% | +134.7% | +282.6% | +247.2% | +289.1% | +7.9% | 29 of 36 | Rs 49,497 | Rs -34,271 | +118.5% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 2.0% away, stop 3x, high VIX only | 77 | 82% | +52.1% | -0.3% | +169.0% | +220.8% | +203.1% | +224.1% | +6.1% | 18 of 36 | Rs 47,068 | Rs -34,271 | +107.9% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 3.0% away, hold, every week | 154 | 95% | +78.0% | +25.6% | +93.9% | +197.5% | +166.0% | +203.6% | +5.5% | 32 of 36 | Rs 27,704 | Rs -27,704 | +98.1% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 3.0% away, hold, high VIX only | 77 | 95% | +58.0% | +4.9% | +99.1% | +162.0% | +145.7% | +165.0% | +4.5% | 21 of 36 | Rs 27,704 | Rs -27,704 | +90.8% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 3.0% away, stop 2x, every week | 154 | 91% | +69.7% | +25.8% | +71.3% | +166.8% | +133.4% | +173.3% | +4.6% | 31 of 36 | Rs 37,423 | Rs -27,704 | +67.4% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 3.0% away, stop 2x, high VIX only | 77 | 88% | +48.3% | +0.7% | +76.5% | +125.4% | +107.9% | +128.7% | +3.5% | 20 of 36 | Rs 37,423 | Rs -27,704 | +54.3% | no | **no**: about Rs 141,294 needed | no limit |
| NIFTY: sell 3.0% away, stop 3x, every week | 154 | 92% | +68.3% | +14.1% | +75.2% | +157.7% | +124.8% | +164.0% | +4.4% | 30 of 36 | Rs 37,423 | Rs -27,704 | +58.3% | no | **no**: about Rs 124,729 needed | no limit |
| NIFTY: sell 3.0% away, stop 3x, high VIX only | 77 | 90% | +48.3% | -2.8% | +80.4% | +125.8% | +108.5% | +129.1% | +3.5% | 19 of 36 | Rs 37,423 | Rs -27,704 | +54.7% | no | **no**: about Rs 141,294 needed | no limit |
| BANKNIFTY: sell 1.0% away, hold, every week | 147 | 69% | +326.8% | +82.1% | +224.1% | +633.1% | +618.5% | +638.9% | +17.6% | 26 of 36 | Rs 61,430 | Rs -38,856 | +330.8% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.0% away, hold, high VIX only | 70 | 70% | +205.5% | -26.9% | +250.8% | +429.3% | +422.3% | +432.1% | +11.9% | 16 of 36 | Rs 53,042 | Rs -38,856 | +248.7% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 1.0% away, stop 2x, every week | 147 | 67% | +276.5% | +149.9% | +148.1% | +574.4% | +557.8% | +581.0% | +16.0% | 24 of 36 | Rs 68,773 | Rs -38,269 | +272.1% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.0% away, stop 2x, high VIX only | 70 | 67% | +121.3% | -12.4% | +204.6% | +313.4% | +305.7% | +316.4% | +8.7% | 15 of 36 | Rs 68,773 | Rs -38,269 | +132.8% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 1.0% away, stop 3x, every week | 147 | 69% | +326.8% | +105.4% | +211.7% | +643.9% | +628.6% | +649.9% | +17.9% | 25 of 36 | Rs 58,994 | Rs -38,269 | +341.5% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.0% away, stop 3x, high VIX only | 70 | 70% | +205.5% | -12.4% | +233.8% | +426.8% | +419.6% | +429.6% | +11.9% | 15 of 36 | Rs 47,672 | Rs -38,269 | +246.2% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 1.5% away, hold, every week | 147 | 78% | +290.4% | +92.9% | +264.7% | +648.1% | +633.4% | +653.8% | +18.0% | 26 of 36 | Rs 43,980 | Rs -36,377 | +393.2% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.5% away, hold, high VIX only | 70 | 74% | +179.6% | -28.3% | +246.2% | +397.5% | +390.5% | +400.3% | +11.0% | 16 of 36 | Rs 45,228 | Rs -36,377 | +240.4% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 1.5% away, stop 2x, every week | 147 | 74% | +284.1% | +143.0% | +185.9% | +613.0% | +596.3% | +619.6% | +17.0% | 26 of 36 | Rs 62,703 | Rs -36,377 | +358.1% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.5% away, stop 2x, high VIX only | 70 | 70% | +132.6% | -14.3% | +201.8% | +320.1% | +312.3% | +323.1% | +8.9% | 15 of 36 | Rs 62,703 | Rs -36,377 | +163.0% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 1.5% away, stop 3x, every week | 147 | 77% | +253.6% | +113.1% | +236.3% | +603.1% | +587.6% | +609.2% | +16.8% | 26 of 36 | Rs 62,703 | Rs -36,377 | +348.2% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 1.5% away, stop 3x, high VIX only | 70 | 73% | +142.8% | -14.3% | +214.7% | +343.2% | +335.9% | +346.1% | +9.5% | 14 of 36 | Rs 62,703 | Rs -36,377 | +186.1% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 2.0% away, hold, every week | 147 | 86% | +255.1% | +78.4% | +287.6% | +621.2% | +606.5% | +627.0% | +17.3% | 27 of 36 | Rs 37,398 | Rs -33,780 | +404.9% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 2.0% away, hold, high VIX only | 70 | 83% | +170.5% | -26.5% | +242.3% | +386.3% | +379.3% | +389.1% | +10.7% | 17 of 36 | Rs 38,359 | Rs -33,780 | +249.4% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 2.0% away, stop 2x, every week | 147 | 81% | +241.4% | +91.1% | +214.8% | +547.3% | +530.8% | +553.8% | +15.2% | 26 of 36 | Rs 58,318 | Rs -33,780 | +331.0% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 2.0% away, stop 2x, high VIX only | 70 | 79% | +121.6% | -13.8% | +214.8% | +322.6% | +314.9% | +325.6% | +9.0% | 16 of 36 | Rs 58,318 | Rs -33,780 | +185.6% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 2.0% away, stop 3x, every week | 147 | 84% | +227.3% | +75.2% | +254.8% | +557.3% | +541.7% | +563.4% | +15.5% | 25 of 36 | Rs 58,318 | Rs -33,780 | +340.9% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 2.0% away, stop 3x, high VIX only | 70 | 80% | +131.5% | -13.8% | +214.8% | +332.5% | +325.1% | +335.4% | +9.2% | 15 of 36 | Rs 58,318 | Rs -33,780 | +195.5% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 3.0% away, hold, every week | 147 | 92% | +171.6% | +67.6% | +205.9% | +445.2% | +430.5% | +450.9% | +12.4% | 30 of 36 | Rs 26,601 | Rs -26,601 | +283.1% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 3.0% away, hold, high VIX only | 70 | 90% | +129.1% | -20.4% | +179.3% | +288.0% | +281.0% | +290.8% | +8.0% | 18 of 36 | Rs 26,601 | Rs -26,601 | +183.1% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 3.0% away, stop 2x, every week | 147 | 85% | +151.0% | +65.2% | +156.0% | +372.2% | +355.9% | +378.6% | +10.3% | 28 of 36 | Rs 43,024 | Rs -26,601 | +210.2% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 3.0% away, stop 2x, high VIX only | 70 | 84% | +92.0% | -11.6% | +153.9% | +234.3% | +226.6% | +237.3% | +6.5% | 15 of 36 | Rs 43,024 | Rs -26,601 | +129.4% | no | **no**: about Rs 138,566 needed | no limit |
| BANKNIFTY: sell 3.0% away, stop 3x, every week | 147 | 88% | +136.3% | +70.1% | +166.9% | +373.3% | +357.7% | +379.4% | +10.4% | 27 of 36 | Rs 43,024 | Rs -26,601 | +211.2% | no | **no**: about Rs 131,051 needed | no limit |
| BANKNIFTY: sell 3.0% away, stop 3x, high VIX only | 70 | 84% | +86.5% | -11.6% | +153.9% | +228.8% | +221.2% | +231.8% | +6.4% | 15 of 36 | Rs 43,024 | Rs -26,601 | +123.9% | no | **no**: about Rs 138,566 needed | no limit |

## Limits

- End-of-day prices only: no intraday entry, exit or stop was tested.
- No buy and sell quotes. A closing price may not have been tradable. Slippage is assumed.
- The largest fall counts closed trades only. Open positions could have been much further down.
- The old rules were made with this data visible. 2025 and 2026 were not read into the test.
- Today's costs and lot sizes are applied to all years. Margin was not checked with any broker.

## Data coverage

- NIFTY: 736 option days, 155 weekly cycles, 0 days without an index close, 3 without India VIX, 1 expiries without an index close
- BANKNIFTY: 722 option days, 149 weekly cycles, 0 days without an index close, 3 without India VIX, 1 expiries without an index close

## Monthly ROI: named strategies

| Month | iron condor | short strangle | long straddle | direction buy | V2 | V3 |
|---|---|---|---|---|---|---|
| 2022-01 | -46.9% | -38.4% | +65.5% | +55.8% | +1.6% | -5.1% |
| 2022-02 | -8.5% | -31.4% | +19.3% | +40.2% | +5.9% | -4.7% |
| 2022-03 | +17.8% | +61.9% | -66.1% | -59.8% | +7.2% | +0.0% |
| 2022-04 | +19.4% | +30.8% | -45.5% | -58.3% | +2.6% | -19.3% |
| 2022-05 | -6.6% | +8.5% | -29.9% | +44.8% | +2.6% | +0.0% |
| 2022-06 | +13.4% | +4.1% | -7.8% | +34.8% | +3.4% | +0.3% |
| 2022-07 | -18.4% | -12.7% | +38.0% | +24.4% | +1.8% | -9.6% |
| 2022-08 | +17.9% | +26.9% | -4.2% | +24.4% | +1.8% | +4.5% |
| 2022-09 | +11.1% | +31.3% | -72.8% | -27.4% | +2.5% | +7.4% |
| 2022-10 | +7.4% | +17.7% | -9.1% | -12.4% | +1.2% | +3.2% |
| 2022-11 | +13.4% | +18.7% | -44.9% | -8.7% | +1.3% | +3.6% |
| 2022-12 | +2.8% | +10.4% | -8.9% | -10.2% | +2.3% | +6.7% |
| 2023-01 | +11.1% | +16.1% | -46.3% | -12.2% | +1.1% | +4.8% |
| 2023-02 | +0.3% | +11.3% | -33.9% | -51.4% | +3.1% | -3.0% |
| 2023-03 | -3.9% | +3.1% | -35.7% | +11.5% | +2.0% | +6.8% |
| 2023-04 | +2.1% | +5.5% | +22.7% | +43.6% | +1.6% | +1.4% |
| 2023-05 | +4.0% | +7.6% | +8.0% | +20.7% | +1.3% | +2.3% |
| 2023-06 | +3.5% | +7.1% | -40.1% | -17.6% | +1.5% | +2.3% |
| 2023-07 | -2.9% | +1.7% | +15.2% | +44.1% | +2.5% | +4.0% |
| 2023-08 | +6.5% | +11.0% | -47.2% | -37.4% | +1.6% | -15.3% |
| 2023-09 | -7.6% | -3.8% | +47.4% | +37.9% | +1.9% | +2.8% |
| 2023-10 | -22.0% | -28.4% | +35.9% | +46.5% | +1.5% | +2.7% |
| 2023-11 | +1.3% | +6.0% | -0.5% | +23.4% | +1.8% | +4.1% |
| 2023-12 | -28.7% | -21.7% | +57.5% | +76.9% | +3.3% | +0.4% |
| 2024-01 | +6.5% | +13.5% | -26.1% | -32.6% | +2.7% | -17.9% |
| 2024-02 | +32.1% | +43.8% | -98.3% | -60.3% | +4.8% | +16.5% |
| 2024-03 | +16.3% | +22.0% | -55.6% | -37.7% | +2.0% | -1.1% |
| 2024-04 | -11.7% | -5.6% | +23.0% | -29.6% | +3.1% | +10.3% |
| 2024-05 | -18.1% | -9.4% | +72.1% | -5.1% | +1.6% | +1.8% |
| 2024-06 | +31.5% | +66.6% | -82.0% | +11.1% | +3.1% | +13.1% |
| 2024-07 | +23.2% | +33.4% | -54.1% | -7.2% | +3.8% | +8.2% |
| 2024-08 | -1.0% | +7.4% | +15.5% | +27.2% | +3.5% | +8.9% |
| 2024-09 | -3.9% | +4.8% | +2.0% | +49.6% | +4.7% | +2.1% |
| 2024-10 | -26.2% | -25.1% | +9.2% | -9.6% | -6.1% | -18.4% |
| 2024-11 | +0.4% | +12.7% | -56.0% | +14.1% | +3.0% | +14.2% |
| 2024-12 | -34.2% | -28.4% | +33.9% | -14.2% | +4.4% | +2.8% |
