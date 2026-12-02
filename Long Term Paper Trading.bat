@echo off
title ABHI AI Trader - Long Term Paper Trading
rem First downloads any missing NSE daily files, then PAPER trades the chosen long-term strategy
rem (momentum top 10, skip jumpy shares, 6-month hold) on Rs 1 lakh. No broker, no orders, not a suggestion.
rem Writes data\long_term\paper\PAPER_REPORT.md and adds to paper_trades.csv (never rewritten).
cd /d "%~dp0"
python -I tools\download_nse_daily.py
python -I long_term\paper_long_term.py
start "" "data\long_term\paper\PAPER_REPORT.md"
pause
