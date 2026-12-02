# data_quality

The gate that stops bad data.

| File | What it does |
|---|---|
| `check_data.py` | Rejects old, missing, repeated, impossible or disagreeing data |

`clean_minute_day.py` applies the fixed rules to 1-minute candles before the strategy sees them.
