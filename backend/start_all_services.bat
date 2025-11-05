@echo off
title Stock Prediction Services Starter
color 0B

echo ================================================================
echo         Stock Prediction Application - Service Starter
echo ================================================================
echo.

cd /d "%~dp0"

REM Check if scheduler is already running
tasklist /FI "IMAGENAME eq pythonw.exe" 2>NUL | find /I /N "pythonw.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [INFO] Scheduler already running
) else (
    echo [STARTING] Background data scheduler...
    start /B pythonw auto_scheduler.py
    echo [SUCCESS] Scheduler started in background
)

echo.
echo ================================================================
echo Services Status:
echo ================================================================
echo.
echo Background Scheduler: RUNNING (updates CSV at 4 PM daily)
echo.
echo You can now:
echo   1. Start your Flask API: python app/main.py
echo   2. Start your Frontend: npm start (in frontend folder)
echo.
echo The scheduler runs independently and keeps CSV updated.
echo ================================================================
echo.

choice /C YN /M "Do you want to start the Flask API now"
if errorlevel 2 goto :END
if errorlevel 1 goto :START_API

:START_API
echo.
echo Starting Flask API...
python app/main.py
goto :END

:END
pause