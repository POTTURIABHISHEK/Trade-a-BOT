# strategies

The approved condition rules and how one is matched (`docs/ARCHITECTURE.md`, section 7). No rule is approved yet, so the tool's answer is always "No trade".

| File | What it does |
|---|---|
| `opening_range_breakout.py` | The first idea being tested. Not approved |
| `strategy_registry.py` | Reads rule cards from `approved/` and hands over only unchanged, approved ones |
| `match_and_rank.py` | Checks each rule's conditions (true, false, unknown) and settles clashes |
