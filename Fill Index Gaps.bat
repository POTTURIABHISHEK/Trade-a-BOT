@echo off
rem Double-click after putting NSE downloads in data\daily_prices\index_gap_fill\NIFTY and \INDIA_VIX.
rem First shows what it would fill, then asks before changing anything. Reads local files only.
cd /d "%~dp0"
python -I tools\fill_index_gaps.py
if errorlevel 1 goto end
echo.
set /p ANSWER=Type YES to fill these days:
if /i "%ANSWER%"=="YES" python -I tools\fill_index_gaps.py --apply
:end
echo.
echo When finished, go back to Claude and type: check the index gap fill
pause
