@echo off
rem Double-click to run (or continue) the 9:45 check. It reads saved prices only and places no orders.
cd /d "%~dp0"
python -I -u research_day_types\run_morning_check.py
echo.
echo When finished, go back to Claude and type: check the 9:45 result
pause
