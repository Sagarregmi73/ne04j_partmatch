@echo off
REM Part Replacement System - Windows Start Script

echo Starting Part Replacement System...

REM Check if .env exists
if not exist .env (
    echo Error: .env file not found!
    echo Please copy .env.example to .env and configure your database credentials.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create uploads directory
if not exist uploads mkdir uploads

REM Start the application
echo Starting FastAPI application...
echo Access API at: http://localhost:8000
echo Access Swagger docs at: http://localhost:8000/docs
echo.

uvicorn main:app --reload --host 0.0.0.0 --port 8000
