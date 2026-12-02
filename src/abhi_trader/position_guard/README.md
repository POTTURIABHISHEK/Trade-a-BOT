# position_guard

Watches open trades. Not connected to live prices. Flickering and big-player warnings are not built.

| File | What it does |
|---|---|
| `watch_open_trades.py` | Checks each open trade once and lists urgent ones first |
| `exit_rules.py` | Stop, target, time and confirmed-news exits; a stop only moves to less risk |
| `price_warnings.py` | No fresh price, half the planned loss, unconfirmed bad news |
