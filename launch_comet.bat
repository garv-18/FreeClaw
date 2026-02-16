@echo off
setlocal EnableDelayedExpansion
echo [4/4] Waiting for Port 9222...

for /L %%i in (1,1,10) do (
    timeout /t 1 /nobreak >nul
    netstat -an | findstr "9222" >nul
    if !errorlevel! == 0 (
        echo.
        echo ✅ SUCCESS! Chrome is listening on Port 9222.
        echo.
        echo You can now:
        echo 1. Keep this Chrome window open.
        echo 2. Run 'start.bat' and enable Comet Mode.
        echo.
        pause
        exit /b
    )
    echo Waiting... %%i/10
)

echo.
echo ❌ FAILURE: Port 9222 did not open after 10 seconds.
echo Possible reasons:
echo  - Another Chrome instance is still running (ghost process).
echo  - Admin rights required.
echo  - Group Policy blocking remote debugging.
echo.
pause
