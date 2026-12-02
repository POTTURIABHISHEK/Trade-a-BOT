@echo off
rem Double-click ONCE: Windows opens "Live Paper Day.bat" at 09:20 every Monday to Friday while you are logged in.
rem You still type yes and your key in that window (the key is never saved). Undo: "Remove Morning Start.bat".
rem On a market holiday the window starts too: close it (or let it record the holiday).
cd /d "%~dp0"
schtasks /Create /F /TN "Abhi AI Trader - Live Paper Day" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 09:20 /TR "\"%~dp0Live Paper Day.bat\""
if errorlevel 1 (echo Could not create the task.) else (echo Done: Live Paper Day opens at 09:20, Monday to Friday.)
pause
