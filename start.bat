@echo off
echo ==================================================
echo      🦅 FreeClaw Startup Script
echo ==================================================

echo ==================================================
set /p COMET_MODE="Enable Comet Mode (Attach to running Chrome)? (y/n): "
if /i "%COMET_MODE%"=="y" (
    set CONNECT_TO_CHROME=true
    echo [Comet Mode] ENABLED: Will attach to 127.0.0.1:9222
) else (
    set CONNECT_TO_CHROME=false
    echo [Comet Mode] DISABLED: Will launch new browser
)
echo.

echo [1/2] Launching Brain (Server)...
start "FreeClaw Brain (Server)" cmd /k "cd server && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo Waiting for server to initialize...
timeout /t 3 /nobreak >nul

echo [2/2] Launching Nervous System (Client)...
start "FreeClaw Client (Alt+Space)" cmd /k "python client/main.py"

echo.
echo ✅ System is active!
echo    - Server: http://127.0.0.1:8000
echo    - Hotkey: Alt+Space
echo.
pause
