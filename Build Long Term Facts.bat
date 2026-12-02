@echo off
title ABHI AI Trader - Build Long Term Facts
rem Double-click after new daily files or company-action files are saved. Reads saved files only: no internet,
rem no broker, no orders. Takes about 10 to 15 minutes. Then open the dashboard and choose Long term.
cd /d "%~dp0"
python -I long_term\build_long_term_facts.py
echo.
pause
