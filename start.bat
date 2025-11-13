@echo off
echo ========================================
echo   HOSTEL MANAGEMENT SYSTEM API SERVER
echo ========================================
echo.
echo Starting server...
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Run the server
python run_server.py

echo.
echo Server stopped.
pause