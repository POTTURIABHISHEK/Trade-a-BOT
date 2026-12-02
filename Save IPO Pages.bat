@echo off
title ABHI AI Trader - Save IPO pages
cd /d "%~dp0"
if not exist "data\ipo\inbox" mkdir "data\ipo\inbox"
rem Opens ipoindex.in in your browser and the folder to save its pages into.
rem In Chrome press Ctrl+S, choose "Webpage, HTML Only", and save into the folder that opens.
rem Save the home page and each IPO page you want scored. Then press Refresh on the New IPOs screen.
start "" "https://ipoindex.in/"
explorer "data\ipo\inbox"
