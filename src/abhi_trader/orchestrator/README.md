# orchestrator

The master controller: runs the trading day in the right order.

| File | What it does |
|---|---|
| `trading_day.py` | Runs each step of the trading day and enforces time limits |
| `schedule.py` | Says when each job starts, using the trading times setting and holidays |
| `stop_control.py` | The Stop switch: blocks new entries, keeps protection and exits allowed |
| `single_instance.py` | Lets only one copy run on a computer |
| `safe_start.py` | Start-up checks before any new entry |
| `make_suggestions.py` | Runs the checks in order and returns suggestions or "No trade", and records why |
