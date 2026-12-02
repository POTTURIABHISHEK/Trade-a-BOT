# Changelog

What changed, newest first. From the first commit on, git keeps every change: use `git log` to see them and
`git diff <commit>` to see exactly what a change did. Before that commit no earlier versions were saved, so the
baseline below lists by file date (not by line) what is new on 2 Dec 2026 and what is older.

## Rule for every change from now on

- One change = one commit, with a message that says what changed and why (the plan or result doc it follows).
- Paper-trading code (`tools/live_paper_day.py`, `tools/situation_check.py`, `tools/paper_portfolio.py`, the cards
  in `src/abhi_trader/strategies/approved/`) changes only with the owner's OK, and the full test suite must pass.
- Research tools write a plan in `docs/CLIMATE_TEST_PLAN.md` BEFORE the run, and a result doc after.
- Never committed: `data/` (Kotak data is for personal use only), `.env` (dashboard password), any key.

## 2 Dec 2026: baseline commit (paper trading of the round-W1 system starts)

### NEW today: the options system that is now paper traded

- `tools/paper_portfolio.py` (+ `tests/unit/test_paper_portfolio.py`): the round-W1 system. From the situation
  entries saved at 15:05 it takes each distinct spread once, in the tested order D, F, A, E, B, I, G, H, C, while
  the capital of all open spreads stays within Rs 1.5 lakh (portfolio capital: put and call spreads on one expiry
  offset). Book: `data/live_day_check/portfolio_paper.csv`; shown by option 9 and at the end of a live day.
- Card A: the 8 cards `nifty_*_put_spread_3pct_500` were RENAMED `nifty_*_put_spread_3pct_400`, wing 500 -> 400
  (`docs/WORST_MONTH_STUDY.md`, fix F4).
- 8 new cards (ranks 18-25): leftover and expiry-day situations (`docs/CLIMATE_TEST_RESULT.md` rounds 25-30).
- `tools/situation_check.py`: leftover situations, third expiry, yesterday's move, iron condor pairs; NEW refusal of
  any spread whose credit after charges is zero or less (the old 500-point loss cap had hidden this).
- `tools/live_paper_day.py`: third expiry; runs the paper portfolio after the situation check.
- `tools/option_price_estimate.py`: the learned ratios are saved in `data/options_end_of_day/estimate_ratios.json`
  (learning took about 4 minutes at 15:05; now seconds).
- `tools/measured_spreads.py`: real slippage from live quotes (valid after 200+ quotes on 10+ days).

### NEW today: research behind it (results only, nothing live)

- Coverage: `tools/situation_search7.py`, `tools/situation_frequency.py`, `tools/which_rule_blocks.py`.
- ROI: `tools/situation_roi.py`, `tools/roi_loop.py` (R1-R7), `tools/roi_root_cause.py`, `tools/sigma_spreads.py`
  (S1-S2), `tools/intraday_exit_test.py` (X1), `tools/roi_loop_l1.py` (L1-L2), `tools/roi_loop_l3.py` (L3).
- Worst months: `tools/worst_month_study.py`, `tools/worst_month_fix.py` (W1).
- Docs: `docs/SITUATION_ROI.md`, `docs/ROI_ROOT_CAUSE.md`, `docs/ROI_LOOP_RESULT.md`, `docs/SIGMA_SPREADS_RESULT.md`,
  `docs/INTRADAY_EXIT_RESULT.md`, `docs/WORST_MONTH_STUDY.md`; plans appended to `docs/CLIMATE_TEST_PLAN.md`.
- Tests: `tests/unit/test_roi_capital.py`, `tests/unit/test_measured_spreads.py`.
- `pyproject.toml`: research libraries pinned (`[research]`).

### Also changed on 2 Dec 2026 (other work: long-term, IPO, dashboard)

- `long_term/` (factors, backtest, paper long-term, target loop) and `docs/LONG_TERM_*.md`.
- `ipo_analysis/` (live IPOs, scorecard) and `docs/IPO_ANALYSIS_PLAN.md`.
- Dashboard: `src/abhi_trader/dashboard/web_app.py`, `frontend/src/` (IPO and long-term pages).
- `tools/download_nse_daily.py`, `research_short/corporate_actions.py`, several `.bat` launchers.

### OLDER (28 Nov - 1 Dec 2026 and before)

Everything else: the day-type research (`research_day_types/`), losses and short research, the F&O daily tests
(`research_fno/`), the old backtester (`backtesting/`), the in-day check, the Kotak and NSE sources (`src/`), the
first situation rounds (`tools/situation_search6.py` rounds 6-27) and the 17 earlier option cards.
See `docs/FILE_GUIDE.md` for what every file does.
