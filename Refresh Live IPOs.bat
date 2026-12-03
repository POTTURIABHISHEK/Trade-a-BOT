@echo off
title ABHI AI Trader - Refresh live IPOs
cd /d "%~dp0"
rem Asks Gemini (authorised sources only) for open and coming IPOs and scores them. Needs GEMINI_API_KEY in the .env file.
python -I ipo_analysis\live_ipos.py
echo.
pause
