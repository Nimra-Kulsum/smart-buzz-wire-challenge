@echo off
title Smart Buzz Wire Challenge - Local Dashboard
cd /d "%~dp0"
echo Starting Smart Buzz Wire Local App at http://127.0.0.1:5000 ...
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:5000"
".venv\Scripts\python.exe" -m backend.app
pause
