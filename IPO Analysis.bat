@echo off
title ABHI AI Trader - IPO Analysis
cd /d "%~dp0"
python -I ipo_analysis\analyse_ipo.py
echo.
pause
