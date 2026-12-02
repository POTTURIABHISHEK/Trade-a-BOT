# ABHI AI Trader

A private tool, for its owner only, that will analyse, decide, trade and monitor using news, market data and technical analysis.

**Status: nothing trades. Stages 2 and 4 are built on this PC and stage 3 is partly built. Trade suggestions come first, automatic orders later; neither exists yet. Most other code files are still described placeholders.**

## Try it
Run these in this folder. Nothing is sent anywhere.
`Open Dashboard.bat` (double-click) opens the screens with a password login, on this PC only.
`Download Kotak Sample.bat` (double-click) starts the Kotak sample download; read the terms note it shows first.
`Build Long Term Facts.bat` (double-click) works out the Long term screen's facts from the saved files (10-15 minutes).
`Backtest Long Term Factors.bat` backtests quarterly share picking by the long-term price factors (`docs/LONG_TERM_BACKTEST.md`).
`Long Term Strategy Search.bat` backtests concentrated long-term strategies against NIFTY (`docs/LONG_TERM_STRATEGIES.md`).
`Download NSE Daily.bat` fetches NSE's free end-of-day files for missing days. `Long Term Paper Trading.bat` downloads, then
paper trades the chosen long-term strategy (`data/long_term/paper/PAPER_REPORT.md`; paper only, no orders).
`Test Long Term Factors.bat` tests the long-term price factors on 2017-2024 and writes `docs/LONG_TERM_FACTORS_TEST.md` (10-15 minutes).

```
python -I tools/dry_run.py
python -I tools/stop_switch.py stop "testing"
python -I tools/dry_run.py
python -I tools/stop_switch.py resume "test finished"
python -m pytest -q
python -I tools/check_all_data.py
python -I tools/describe_saved_days.py
python -I tools/download_sample.py            (shows the plan only)
python -I tools/download_sample.py --download (asks for your Upstox token, hidden)
python -I tools/download_kotak_sample.py            (shows the Kotak plan only)
python -I tools/download_kotak_sample.py --download (read the terms note; asks for your consumer key, hidden)
python -I tools/download_kotak_history.py           (shows the full download plan only)
python -I tools/run_orb_test.py                    (the approved test; needs the full download)
npm test                                          (in frontend/: checks the screens)
python -I tools/make_file_guide.py
```
The second dry run should say new entries are blocked. `resume` asks you to type RESUME.

## Start here
**First: `docs/PROJECT_STATUS.md`** (where we are and what is next). `docs/DATA_QUALITY_REPORT.md` shows how good the saved data is.

1. `docs/ARCHITECTURE.md`: how the whole tool should work.
2. `docs/FILE_GUIDE.md`: what each file is for and why.
3. `docs/HOW_TO_MAKE_CHANGES.md`: where to change things.
4. `data/DATA_CATALOG.md`: what data is here and how far it can be trusted.
5. `docs/STAGE_1_FINDINGS.md`: what could block the build, and what to do next.
6. `docs/STRATEGY_CANDIDATES.md`: strategy ideas waiting for testing. None is approved.

## Folders
| Folder | Contents |
|---|---|
| `docs/` | Plans and guides |
| `config/` | Settings you can change |
| `src/abhi_trader/` | The tool, one folder per job |
| `backtesting/` | Testing on past data |
| `tests/` | Checks that the code behaves correctly |
| `data/` | Market and news data (not for source control) |
| `monitor/` | Server silence alert |
| `deploy/` | AWS release and recovery steps |
| `tools/` | Helper programs |
