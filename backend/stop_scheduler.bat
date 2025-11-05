@echo off
echo Stopping background scheduler...
taskkill /F /IM pythonw.exe /T 2>NUL
if %ERRORLEVEL% EQU 0 (
    echo [SUCCESS] Scheduler stopped
) else (
    echo [INFO] Scheduler was not running
)
pause