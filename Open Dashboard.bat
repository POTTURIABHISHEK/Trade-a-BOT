@echo off
rem Double-click to open the dashboard. Keep this window open; close it to stop.
cd /d "%~dp0frontend"
if not exist node_modules call npm ci
call npm run build
if errorlevel 1 goto end
cd /d "%~dp0"
rem Rate every IPO scorecard again, so the New IPOs screen shows the latest ratings
python -I ipo_analysis\ipo_scorecard.py
python -I tools\open_dashboard.py
:end
pause
