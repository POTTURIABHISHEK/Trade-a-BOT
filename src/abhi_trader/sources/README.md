# sources

Brings data in from outside, one file per source.

| File | What it does |
|---|---|
| `kotak_prices.py` | Receives live prices from Kotak |
| `market_history.py` | Reads saved prices and quotes |
| `upstox_history.py` | Asks Upstox for past price candles (read-only; sample use) |
| `kotak_history.py` | Asks Kotak for past price candles (read-only; sample use) |
| `global_markets.py` | Gets GIFT Nifty, US and Asian markets, crude oil and dollar-rupee |
| `exchange_filings.py` | Gets official company announcements and event dates |
| `news_feeds.py` | Gets headlines from approved RSS feeds, scores them and tags why they matter (shown and recorded only) |
