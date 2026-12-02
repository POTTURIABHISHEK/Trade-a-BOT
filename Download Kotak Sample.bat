@echo off
rem Double-click to download the Kotak price sample. The key is typed in this window, hidden, and never saved.
cd /d "%~dp0"
python -I tools\download_kotak_sample.py --download
echo.
pause
