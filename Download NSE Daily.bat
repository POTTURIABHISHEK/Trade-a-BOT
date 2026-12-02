@echo off
title ABHI AI Trader - Download NSE Daily Files
rem Downloads NSE's free end-of-day files for every weekday after the newest saved day (shares, NIFTY, India VIX).
rem Public NSE archive only: no login, no broker, no orders. Run after 7 pm India time on market days.
cd /d "%~dp0"
python -I tools\download_nse_daily.py
pause
