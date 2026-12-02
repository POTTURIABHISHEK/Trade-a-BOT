@echo off
rem Double-click to check which F&O data Kotak gives. The key is typed in this window, hidden, and never saved.
cd /d "%~dp0"
python -I research_fno\check_kotak_fno_data.py --check
echo.
pause
