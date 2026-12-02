@echo off
rem Double-click any time: checks the PC and the data before a paper-trading day, and runs the paper-trading tests.
rem Offline: no key, no internet, no order.
cd /d "%~dp0"
python -I tools\paper_preflight.py --tests
pause
