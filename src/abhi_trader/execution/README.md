# execution

Order handling. **Nothing here can reach Kotak.** Drills: `tests/failure_drills/`.

| File | What it does |
|---|---|
| `order_manager.py` | Sends, tracks, protects and closes orders; no repeats, no second exit. Pretend broker only |
| `reconcile_with_broker.py` | Lists every difference between our records and the broker. Pretend broker only |
| `simulated_broker.py` | The pretend broker, with faults for drills |
| `kotak_orders.py` | Real Kotak orders. NOT built |
