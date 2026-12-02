# Stage 1 findings: what could block the build (28 Nov 2026)

**Stage 1 is not complete.** No account was logged in, no key was opened and no order was sent.

**How sure:** **Read** = the page was opened by a research helper that reported its wording (some summarised). **Reported** = news or a search summary; the original was not opened. **Unknown** = not answered.

## 1. Result

| Topic | Result |
|---|---|
| Automatic orders | **Possible blocker.** Fixed-IP access is reportedly limited to "tech-savvy" investors |
| 1-minute and 5-minute stock history | **Likely solvable at no data fee** through Upstox, which allows private saving and testing; not yet tried (section 4b) |
| Intraday options history | **Not solved** |
| Kotak features | Mostly listed on Kotak's pages; none tried |
| News and filings | **Not solved** for NSE and BSE |
| Global market data, GIFT Nifty | Not researched yet |

## 2. Automatic-order rules

| Finding | How sure | Source |
|---|---|---|
| NSE notice of 20 Nov 2026 (BSE issued a similar one): brokers must not give fixed-IP access to retail clients who are not "Tech-savvy Retail Investors", described as people who develop their own algorithms using programming knowledge | Reported (news article of 24 Nov quoting the notice) | [MediaNama](https://www.medianama.com/2026/11/223-nse-bse-algorithmic-trading-tech-savvy-traders-static-ip-address/) |
| The article says algo clients must also sign that they have no recourse to the exchange's investor grievance process for algo losses | Reported | same |
| How "tech-savvy" is proven, whether code written with AI help counts, and the effective date | **Unknown** | |
| Kotak: whitelist a static IP; others must not route orders through it; API access is for the client's own use | Read | [Kotak Trade API](https://www.kotakneo.com/platform/kotak-neo-trade-api/) |
| Kotak: market orders are not allowed for retail algos; one sent anyway becomes a limit order with price protection | Read | same |
| Kotak page lists limits of 10 orders per second and 10,000 a day | Read | same |
| Registration threshold, order tagging, immediate-or-cancel orders, daily logout | **Unknown from official sources.** NSE's FAQ and terms pages timed out | [NSE FAQ](https://nsearchives.nseindia.com/web/sites/default/files/inline-files/FAQ_Retail%20Algo_03112025_NSE.pdf) |

**Meaning for us:** paper trading does not send orders, so it can be built. **Real orders depend on Kotak confirming that you qualify.** Using the tool only yourself does not by itself settle this.

### Questions to send Kotak
1. I am building my own algorithm for my own account only. Do I qualify as a "Tech-savvy Retail Investor" under the November 2026 notices? What proof or undertaking is needed? I use an AI coding assistant: does that matter?
2. How do I register a static IP from an AWS Mumbai server, and how often can I change it?
3. Does my algorithm need registration or an order tag below 10 orders per second?
4. Which order types and validity types may my algorithm use? How is a stop-loss market (SL-M) order treated? Is IOC allowed?
5. Does a stop order stay at the exchange if my server disconnects or my login session ends?
6. How long does an API session last? May the daily authenticator login be automated?
7. How far back does 5-minute historical data go?
8. What are the live price feed limits?

## 3. Kotak software

| Finding | How sure |
|---|---|
| The older SDK `kotak-neo-api-v2` is archived; the active one is [kotak-neo-python](https://github.com/Kotak-Neo/kotak-neo-python) | Read |
| Order types L, MKT, SL, SL-M; validity DAY and IOC. This does not show what retail algos may use | Read |
| **Bracket and cover orders are not supported**, so our code must stop the stop-loss and the exit from both filling | Read; the handling is our design |
| TOTP login in two steps is documented | Read |
| [Historical data](https://github.com/Kotak-Neo/kotak-neo-python/blob/main/docs/functions/market_data/historical_data.md) includes 5-minute. One date range may cover at most 30 days. The page does not say how far back data exists | Read |
| Historical data needs only the consumer key, not a trading login | Read |
| Kotak lists no API charge and zero brokerage on Trade Free plans. Taxes, exchange and other charges were not checked | Read |
| Live price feed limits | Unknown |

The old project already has read-only Kotak history code. Which SDK version it matches, and how far back it returns data, was not tested.

## 4. Price history

### Stocks, 5-minute
| Finding | How sure |
|---|---|
| Upstox minute candles (1 to 300 minutes, so 5 is in range) are available from January 2022; up to one month per request for 1 to 15 minutes. [Docs](https://upstox.com/developer/api-documentation/v3/get-historical-candle-data/) | Read |
| Upstox says its trading and data APIs are free. [Page](https://upstox.com/trading-api/) | Read |
| A free, read-only "Analytics Token", valid one year, covers historical data and cannot place orders. An account appears to be needed. [Docs](https://upstox.com/developer/api-documentation/analytics-token/) | Read |
| Terms for storing the data and backtesting with it | **Unknown**: the policy pages were not read |
| Data completeness, and history for delisted stocks | Unknown |

Rough size, if limits stay as documented: 200 stocks x 59 months = about 11,800 requests, about 3 hours at 2,000 requests per 30 minutes. This is a calculation, not a trial.

**Fairness problem:** testing only today's Nifty 200 stocks flatters past results. We need which stocks belonged on each past date.

### Options, intraday
- Upstox history for expired contracts needs the paid **Upstox Plus** plan. Its price was not found. How far back it goes is not stated. [Docs](https://upstox.com/developer/api-documentation/get-expired-historical-candle-data/)
- Dhan's documentation links returned only a general page, so its price and depth are unknown. One public [bug report](https://github.com/dhan-oss/DhanHQ-py/issues/153) says rows were missing from expired options data.
- Paid data sellers exist; price and quality were not checked.

**So index option testing is blocked for now.** This fits the plan to build intraday stocks first.

## 4b. 1-minute stock history (checked 29 Nov 2026)
Official pages opened by research helpers. No login, sign-up or price download. Nothing here has been tried.

| Provider | 1-minute history | One request | Published price | Terms for saving and testing |
|---|---|---|---|---|
| **Upstox** | From January 2022 | 1 month | Standard API plan and read-only token: free | **Read: allowed for own private use** |
| Kotak Neo | Offered; how far back is not stated | 30 days | API page: free at present | **Restricts permanent copies unless permitted (section 4c)** |
| Zerodha Kite Connect | Offered; "several years", no minute figure | Not found | Rs 500 a month with history | Not found on the pages read |
| DhanHQ | About 5 years (helper's summary) | 90 days (summary) | Data APIs Rs 499 a month | Not read |
| NSE official data | | | A search summary shows a 1-minute snapshot product at Rs 16,00,000 a year; price sheet not opened | Not read |

**Upstox policy wording** ([API usage policy](https://upstox.com/developer/api-documentation/api-usage-policy/)): storing locally, keeping long term, backtesting and paper trading are each marked allowed, "For your own private use only". Redistribution and showing the data to other users are not allowed. It says no separate exchange data licence is needed for private use through the API. An Upstox account is needed. The general website terms were only partly read.

**Upstox limits:** 50 requests a second, 500 a minute, 2,000 per 30 minutes ([history page](https://upstox.com/developer/api-documentation/v3/get-historical-candle-data/)). The [Analytics Token](https://upstox.com/developer/api-documentation/analytics-token/) is read-only, valid one year.

**Not found:** whether prices are adjusted for splits and bonuses; history for delisted stocks (the [instrument files](https://upstox.com/developer/api-documentation/instruments/) leave them out); data completeness.

**Size estimate, a calculation only:** 200 stocks from January 2022 is about 11,800 requests (about 3 hours at the limits) and about 90 million candles.

Free minute datasets on public sharing sites were seen in a search. Their rights and quality are unchecked; do not use them.

## 4c. Kotak history: terms and technical notes (checked 29 Nov 2026)
The owner chose Kotak history. A **sample downloader was built later on 29 Nov** (`tools/download_kotak_sample.py`), tested with made-up replies and never run on Kotak. It shows the terms note and needs a typed yes before connecting. **The first point below is still open.**

**Terms.** The Trade API Disclaimer on [Kotak's disclaimer page](https://www.kotakneo.com/disclaimer/) (page fetched and wording checked) says: "Unless expressly permitted by Kotak Neo or by the applicable laws, I/ we shall not ... (a) Scrape, build databases, or otherwise create permanent copies of such content, or keep cached copies with the intent of redistributing".
- The same disclaimer lists "Historic & Intraday price feed" among the API's access, and mentions personal use for private software.
- It is **not clear what "such content" covers**: it follows a paragraph about confidential communications. This is not legal advice.
- Saving history for backtesting would be a permanent copy, so **get Kotak's written answer first**.
- It refers elsewhere to separate "Terms of API Trade", which were not found.
- The disclaimer says Kotak may charge for the API; the API page says it is free at present.
- The question may also cover quotes the old tool saved, if they came from Kotak.

**Technical, from the [official SDK](https://github.com/Kotak-Neo/kotak-neo-python) code (commit 346e4c6, 26 Nov 2026, read directly; not run):** 1-minute candles, at most 30 days per request; only the consumer key is needed, no login session; NSE cash stocks are named `nse_cm|<token>` using a daily instrument file; how far back data goes, rate-limit numbers and whether a candle time is its start or end were not found.

**Update, 30 Nov 2026 (as reported by the owner, not seen by the assistant):** the owner spoke with Kotak customer care, who said it is allowed, **for personal use only** of the data received. No written reply is on file; asking for the same answer by email is still advised. Use: the owner's own private backtesting; no sharing or selling. The report did not cover expired F&O history, past buy and sell quotes, or F&O and intraday brokerage.

### Message the owner can send Kotak
> I use Kotak Neo Trade API for my own account only. Your Trade API Disclaimer says I may not "build databases, or otherwise create permanent copies of such content" unless Kotak Neo expressly permits it.
> 1. May I download historical 1-minute and 5-minute candles, store them on my own computer and private server, and use them to backtest and paper test my own strategies? I will not share or sell the data.
> 2. May I also save live quotes for the same private use?
> 3. Is there any limit on how long I may keep the data, or on bulk downloading within your rate limits?
> 4. How far back is 1-minute history available?
> 5. Please send the link to the "Terms of API Trade".

## 5. News, filings and official events

| Source | Finding |
|---|---|
| NSE website | A search summary of [NSE's terms](https://www.nseindia.com/static/nse-terms-of-use) says automated data collection is prohibited, with wording about content made available for download. The page itself timed out |
| BSE feed page | Refused the automated request (403). Terms unknown |
| RBI | Offers [RSS feeds](https://www.rbi.org.in/Scripts/rss.aspx), including press releases. Reuse terms not read |
| SEBI | Offers an [RSS feed](https://www.sebi.gov.in/rss.html). Reuse terms not read |
| Company news from media, Fed calendar, GIFT Nifty, world markets | Not researched yet |

**This also affects the old tool's data.** If it fetched NSE files or pages automatically, check that this is permitted before the new tool does the same. A licensed data or news provider may be needed, and may cost more than the current budget.

## 6. Context worth knowing
SEBI's [FY23 study](https://www.sebi.gov.in/media-and-notifications/press-releases/jul-2024/sebi-study-finds-that-7-out-of-10-individual-intraday-traders-in-equity-cash-segment-make-losses_84948.html) found about 7 in 10 individual intraday stock traders lost money (reported from search results). Reports of SEBI's derivatives studies show most individual F&O traders lost money too. These studies do not measure our system, but they are why testing gates matter.

## 7. What closes Stage 1

| # | Action | Who |
|---|---|---|
| 1 | Send Kotak the questions above | Owner |
| 2 | Decide whether to use Upstox for history. If yes, open the account and read its data terms. Never paste the token into chat | Owner |
| 3 | Open the NSE FAQ and terms in a browser, or ask for help doing so | Owner, with help |
| 4 | Read Upstox usage policy; research news, filings and global data providers and prices | Assistant |
| 5 | After access exists: try a small 5-minute download and check completeness | Both |

**Can continue meanwhile:** Stage 2 (foundation). It needs no market access and sends no orders.
