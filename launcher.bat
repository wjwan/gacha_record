@echo off
REM Gacha Record - Windows Launcher
REM This script sets up and starts the FastAPI server

setlocal enabledelayedexpansion

cls
echo.
echo ╔════════════════════════════════════════╗
echo ║   🎮 Gacha Record - Windows Edition   ║
echo ╚════════════════════════════════════════╝
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    py --version >nul 2>&1
    if errorlevel 1 (
        cls
        echo ❌ Python not found!
        echo.
        echo Please install Python 3.12 or later from https://www.python.org/downloads/
        echo Make sure to check "Add Python to PATH" during installation.
        echo.
        pause
        exit /b 1
    )
    set PYTHON=py
) else (
    set PYTHON=python
)

for /f "tokens=2" %%i in ('%PYTHON% --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python %PYTHON_VERSION%
echo.

REM Create virtual environment if not exists
if not exist "venv" (
    echo Creating virtual environment...
    %PYTHON% -m venv venv
    echo ✓ Virtual environment created
    echo.
)

REM Activate virtual environment
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Install/update requirements
echo Checking dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ Dependencies installed
echo.

echo ════════════════════════════════════════
echo ✅ All systems ready!
echo ════════════════════════════════════════
echo.
echo Starting Gacha Record server...
echo 🌐 Open your browser at: http://127.0.0.1:5173
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the server
python -m uvicorn backend.app:app --host 127.0.0.1 --port 5173 --reload

pause
