@echo off
title ABHI AI Trader - Save IPO pages
cd /d "%~dp0"
if not exist "data\ipo\inbox" mkdir "data\ipo\inbox"
rem Opens the ipoindex home page and the page of every IPO not saved yet, plus the folder to save them into.
rem In Chrome press Ctrl+S on each tab, choose "Webpage, HTML Only", and save into the folder that opens.
rem Then press Refresh on the New IPOs screen. Nothing is downloaded by the tool itself.
start "" "https://ipoindex.in/"
python -I ipo_analysis\open_missing_pages.py
explorer "data\ipo\inbox"
pause
