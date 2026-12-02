@echo off
rem Double-click before 10:15 on a market day. Runs the day on PAPER with live Kotak quotes (read-only, no orders).
rem The key is typed in this window, hidden, and never saved. Keep the window open until about 15:47 (prices are saved at 15:46).
cd /d "%~dp0"
python -I tools\live_paper_day.py --run
pause
