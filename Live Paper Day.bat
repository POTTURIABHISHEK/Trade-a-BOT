@echo off
rem Double-click before 10:15 on a market day (or let "Install Morning Start.bat" open it at 09:20).
rem 1. The preflight check (offline). 2. The day on PAPER with live Kotak quotes (read-only, no orders).
rem The key is typed in this window, hidden, and never saved. Keep the window open until about 15:47.
title Abhi AI Trader - Live Paper Day
cd /d "%~dp0"
python -I tools\paper_preflight.py
if errorlevel 2 goto notready
echo.
python -I tools\live_paper_day.py --run
pause
exit /b
:notready
echo.
echo The day was NOT started: fix the STOP lines above, then double-click again.
pause
exit /b 2
