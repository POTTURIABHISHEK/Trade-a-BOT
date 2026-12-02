# Future-data check: result

Made by `tools/run_future_data_check.py`. It reports no profit and changes no strategy.

- Days checked: **39** (2022-02-01 to 2022-03-31; not the whole test period)
- Versions checked for entry decisions: **149** (old versions and single changes)
- Decision comparisons: 459,546 (includes the two cheating rules)
- Two rules that cheat on purpose: **both caught**
- Versions whose entry decision changed when only later data changed: **0**
- Starting-version trades checked for exits: 1,136; exits that changed when only later data changed: **0**

## What this does not show

- Only the days above were checked. A pass is not proof that no future data is used anywhere.
- Not checked: the opening range breakout engine, the loss patches' exits, F&O tests, IPO checks.
- It cannot find problems already inside the saved data, such as older minute prices changed after a later split.
- It cannot find unrealistic fills (for example the 09:15 versions, already marked not tradable), or rules chosen after results were seen.
- Which days count as normal sessions, and the earlier-day facts, were checked by reading the code only.
