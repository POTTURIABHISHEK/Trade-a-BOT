@echo off
title ABHI AI Trader - Long Term Strategy Search
rem Backtests the fixed long-term strategies (momentum and others) month by month against NIFTY.
rem Writes docs\LONG_TERM_STRATEGIES.md. Reads saved files only: no internet, no broker, no orders.
rem First run about 15 minutes (it saves a price table); later runs take seconds. Delete data\long_term\cache after new prices.
cd /d "%~dp0"
python -I long_term\strategy_search.py
echo.
pause
