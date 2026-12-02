@echo off
rem Double-click to ask Kotak whether it has 1-minute prices from before 2022.
rem It saves no prices and places no orders. Type your key only in this window.
cd /d "%~dp0"
python -I tools\check_kotak_older_history.py --check
echo.
echo When finished, go back to Claude and type: check the older history report
pause
