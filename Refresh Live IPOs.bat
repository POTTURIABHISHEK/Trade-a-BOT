@echo off
title ABHI AI Trader - Refresh live IPOs
cd /d "%~dp0"
rem Asks ChatGPT for open and coming IPOs and scores them. Needs OPENAI_API_KEY in the .env file.
python -I ipo_analysis\live_ipos.py
echo.
pause
