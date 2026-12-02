# F&O: can it be tested, and does it fit Rs 60,000?

Checked on 30 Nov 2026 from public pages only. No broker was connected, nothing was bought and no F&O strategy was tested.

## Answer
**Not ready to test.** The only F&O type that may fit is **buying options**, and the past 1-minute prices needed are not yet available to this project within its Rs 500 a month data budget, as far as checked.

## 1. Past 1-minute prices for expired contracts
| Source | What was found | Cost and account | Not known |
|---|---|---|---|
| Kotak (the owner's account) | Not confirmed by any official page. One third-party developer says candles are given only for contracts that have not expired | Kotak's API page says the Trade API is free at present | Ask Kotak |
| [Dhan, expired options](https://docs.dhanhq.co/docs-export.md) | "minute-level OHLC, IV and OI for expired index and stock options"; "last 5 years", strikes near the current price (up to 10 above and below; reported as 3 for most contracts) | [Rs 499 plus taxes a month](https://dhan.co/support/platforms/dhanhq-api/how-does-the-dhanhq-data-api-subscription-work/) (about Rs 589 if the tax is 18% GST). Dhan account needed | Storage and backtest terms not read. Request limits come from a summary, not exact words. Expired futures not checked |
| [Upstox, expired contracts](https://upstox.com/developer/api-documentation/get-expired-historical-candle-data/) | 1-minute prices, volume and open interest | Upstox Plus only; price not found. Account need not stated on the pages read | The [expiry list](https://upstox.com/developer/api-documentation/get-expiries/) says "up to six months of historical expiries" |

No source read mentioned past **buy and sell quotes**. So slippage could not be measured from this history.

## 2. Does it fit the money and risk limits?
| Type | Finding |
|---|---|
| Futures | Likely too large (index contract value reported as at least about Rs 15 lakh; this is not the margin). Current margins not checked |
| Option selling | The old app's figure was about Rs 1.95 lakh for one lot. Not rechecked |
| Option buying | May fit. The whole price paid can be lost |
| Stock options | Lot sizes not checked |

Nifty lot size: 65 (news and broker reports, for example [this one](https://www.business-standard.com/markets/capital-market-news/nse-announces-reduction-in-derivative-lot-size-for-four-key-indices-125100701081_1.html); the NSE circular itself was not opened).

## 3. Costs: an example, not a quote
Buy and sell one lot of 65 at a made-up price of Rs 100 (Rs 6,500 each way).

| Charge | Rupees | Rate used |
|---|---|---|
| Securities transaction tax | 9.75 | 0.15% on the sale ([NSE page, as returned by search](https://www.nseindia.in/static/products-services/equity-derivatives-securities-transaction-tax)) |
| Exchange | 4.62 | about 0.03553% each way (third-party guides) |
| Stamp, SEBI, GST | 1.04 | third-party guides |
| Brokerage | 0 | [Kotak: Rs 0 per order on Trade Free plans through the Trade API](https://www.kotakneo.com/support/what-is-the-brokerage-for-using-neo-trade-api/); plan not confirmed and F&O not named |
| **Total** | **about 15** | With Rs 10 brokerage per order it would be about 39 |

**Slippage is unknown.** If each fill were Rs 0.50 worse, that would be another Rs 65. With the Rs 300 limit, charges of 15 and that slippage leave about Rs 220, or a price move of about Rs 3.40. With the Rs 150 limit they leave about Rs 70, or about Rs 1.07.

## Before any F&O test
1. Ask Kotak in writing: are 1-minute prices for **expired** option contracts available, how far back, may they be stored for private testing, and does Rs 0 API brokerage apply to F&O on the owner's plan?
2. If not, the owner decides whether to open another account and go over the data budget. Read that provider's terms first.
3. Write the strategy rules and pass marks before seeing results.
4. Decide how slippage will be measured (live quotes, no orders).
