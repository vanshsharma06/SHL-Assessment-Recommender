@echo off
REM SHL Assessment Recommender - Quick Start Script for Windows

echo ==========================================
echo SHL Assessment Recommender - Quick Start
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed. Please install Python 3.11 or higher.
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Node.js is not installed. Please install Node.js 20 or higher.
    pause
    exit /b 1
)

REM Check if .env exists
if not exist "backend\.env" (
    echo Creating .env file from template...
    copy backend\.env.example backend\.env
    echo Please edit backend\.env and add your ANTHROPIC_API_KEY
    echo.
    pause
)

REM Setup Backend
echo Setting up Backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

REM Create necessary directories
if not exist "data\catalog" mkdir data\catalog
if not exist "data\vector_db" mkdir data\vector_db
if not exist "logs" mkdir logs

REM Run catalog scraper
echo Creating SHL catalog...
python scripts\scrape_catalog.py

cd ..

REM Setup Frontend
echo Setting up Frontend...
cd frontend

REM Install dependencies
echo Installing Node.js dependencies...
call npm install

REM Create .env if it doesn't exist
if not exist ".env" (
    echo Creating frontend .env file...
    copy .env.example .env
)

cd ..

echo.
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo To start the application:
echo.
echo Terminal 1 (Backend):
echo   cd backend
echo   venv\Scripts\activate
echo   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
echo.
echo Terminal 2 (Frontend):
echo   cd frontend
echo   npm run dev
echo.
echo Then open http://localhost:5173 in your browser
echo.
pause
