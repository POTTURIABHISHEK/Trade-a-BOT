@echo off
rem Double-click. The key is typed in this window, hidden, and never saved.
cd /d "%~dp0"
python -I tools\download_kotak_history.py --january-check
echo.
pause
