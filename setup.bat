@echo off
REM Gacha Record - Windows Setup Script
REM Run this once to set up the project

cls
echo 🚀 Setting up Gacha Record...
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    py --version >nul 2>&1
    if errorlevel 1 (
        echo ❌ Python 3 not found. Please install Python 3.12 or later.
        echo Download from: https://www.python.org/downloads/
        echo.
        echo Make sure to:
        echo 1. Check "Add Python to PATH" during installation
        echo 2. Choose "Install for all users" if available
        echo.
        pause
        exit /b 1
    )
)

echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Run: launcher.bat
echo 2. Open browser to: http://127.0.0.1:5173
echo.
pause
