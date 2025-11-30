@echo off
cd /d %~dp0
echo ==========================================
echo GeoAI-Agents - Windows Setup
echo ==========================================

REM Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH. Please install Python 3.9+ and try again.
    pause
    exit /b 1
)

REM Create Virtual Environment
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
) else (
    echo Virtual environment already exists.
)

REM Activate Virtual Environment
echo Activating virtual environment...
call .venv\Scripts\activate

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install Dependencies
if exist "requirements.txt" (
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    echo requirements.txt not found!
    pause
    exit /b 1
)

REM Setup .env
if not exist ".env" (
    if exist ".env.example" (
        echo Creating .env from .env.example...
        copy .env.example .env
        echo Please edit .env with your ArcGIS credentials.
    )
)

echo.
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo To run the application:
echo 1. .venv\Scripts\activate
echo 2. streamlit run app.py
echo.
echo Or just run: run_app.bat (if created)
echo.
pause
