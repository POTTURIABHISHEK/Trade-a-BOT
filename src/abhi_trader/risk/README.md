# risk

Protects the money. The amounts are in `config/risk_limits.toml`.

| File | What it does |
|---|---|
| `check_limits.py` | The money and trade limits, and a second check of each size |
| `calculate_trade_size.py` | Quantity from risk, stop, charges, cash and liquidity |
| `capital_plan.py` | The owner's own money plan: buckets, limits, checks, saved plans, change log, and the answer to "may this bucket take a new entry?" |
| `confidence_levels.py` | Confidence from results. Level numbers are not decided, so everything is unproven |
