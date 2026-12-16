@echo off
title Smart Buzz Wire Challenge - Public Demo Showcase
cd /d "%~dp0public_demo"
echo ================================================================
echo Starting Smart Buzz Wire PUBLIC DEMO on Port 5050...
echo Local Browser: http://127.0.0.1:5050
for /f "tokens=2 delims=: " %%a in ('ipconfig ^| findstr /R "IPv4"') do (
    echo Same-WiFi Share URL: http://%%a:5050
)
echo ================================================================
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:5050"
"..\.venv\Scripts\python.exe" app.py
pause
