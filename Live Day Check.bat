@echo off
rem Double-click: record the day's nature before 9:15 and during the day (options 6-7), the situation check (options 8-9), and score it later. No orders, no internet connection.
cd /d "%~dp0"
python -I tools\live_day_check.py
pause
