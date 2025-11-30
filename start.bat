@echo off
REM Quick Start Script for Windows
REM AI Watermark Remover

echo.
echo ========================================
echo   AI Watermark Remover - Quick Start
echo ========================================
echo.

echo Checking Python version...
python --version
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.9 or higher.
    pause
    exit /b 1
)

echo.
echo Creating virtual environment...
python -m venv venv

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Creating necessary directories...
if not exist "uploads" mkdir uploads
if not exist "outputs" mkdir outputs
if not exist "static" mkdir static

echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo Starting server...
echo   Access at: http://localhost:8000
echo   API docs at: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python main.py
