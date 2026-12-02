@echo off
rem Double-click before pushing to git: builds the check image and runs, in a clean Linux box, the screen tests and
rem build, every Python test, the paper preflight and a dashboard server check. Needs Docker Desktop running.
rem The key, .env and data\ are never copied in; data\ is mounted READ-ONLY for the run (it stays on this PC).
title Abhi AI Trader - Docker Check
cd /d "%~dp0"
docker info >/dev/null 2>&1
if errorlevel 1 goto nodocker
docker build -t abhi-ai-trader-check .
if errorlevel 1 goto failed
docker run --rm --mount "type=bind,src=%~dp0data,dst=/app/data,readonly" abhi-ai-trader-check
if errorlevel 1 goto failed
echo.
echo DOCKER CHECK PASSED: safe to push.
pause
exit /b
:nodocker
echo Docker Desktop is not running: start it, wait until it says "Engine running", then double-click again.
pause
exit /b 1
:failed
echo.
echo DOCKER CHECK FAILED: the reason is above. Do not push yet.
pause
exit /b 1
