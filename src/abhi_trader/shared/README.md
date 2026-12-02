# shared

Small parts used by many other files.

| File | What it does |
|---|---|
| `message_formats.py` | Defines what each agent sends to the next, with time, expiry and status |
| `database.py` | Connects to the database |
| `clock.py` | Gives the correct India time and lets tests replay a past time |
| `money.py` | Does exact money, price step and lot size calculations |
| `settings.py` | Reads and checks the config files |
