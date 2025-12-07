@echo off
REM Universal Web Scraper - Windows Setup and Run Script
REM This script sets up the environment and starts the server on http://localhost:8000

echo.
echo ========================================
echo Universal Web Scraper - Starting Setup
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)

echo Checking Python version...
python --version

REM Create virtual environment if it doesn't exist
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo    Virtual environment created
) else (
    echo Virtual environment already exists
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
python -m pip install -q --upgrade pip
pip install -q -r requirements.txt
echo    Dependencies installed

REM Install Playwright browsers
echo Installing Playwright browsers...
playwright install chromium
echo    Playwright browsers ready

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Starting server on http://localhost:8000
echo Press Ctrl+C to stop the server
echo.

REM Start the server
python main.py
