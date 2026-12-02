@echo off
rem Double-click to run the dashboard in Docker and open it: http://127.0.0.1:8891/ (this PC only, not the network).
rem Log in with the same password as "Open Dashboard.bat" (.env). .env and data\ are mounted read-only, never copied.
rem Stop it: "docker stop abhi-ai-trader-dashboard", or the stop button in Docker Desktop.
title Abhi AI Trader - Docker Dashboard
cd /d "%~dp0"
docker info >/dev/null 2>&1
if errorlevel 1 goto nodocker
docker build -t abhi-ai-trader-check .
if errorlevel 1 goto failed
docker rm -f abhi-ai-trader-dashboard >/dev/null 2>&1
docker run -d --name abhi-ai-trader-dashboard -p 127.0.0.1:8891:8890 --mount "type=bind,src=%~dp0.env,dst=/app/.env,readonly" --mount "type=bind,src=%~dp0data,dst=/app/data,readonly" abhi-ai-trader-check python -I docker/serve_dashboard.py
if errorlevel 1 goto failed
timeout /t 3 >nul
docker logs abhi-ai-trader-dashboard
start "" http://127.0.0.1:8891/
pause
exit /b
:nodocker
echo Docker Desktop is not running: start it, wait until it says "Engine running", then double-click again.
pause
exit /b 1
:failed
echo Could not start the dashboard in Docker: the reason is above.
pause
exit /b 1
