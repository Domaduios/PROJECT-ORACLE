@echo off
echo ========================================
echo  PROJECT ORACLE - Starting Backend
echo ========================================
echo.

cd /d "%~dp0backend"

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate

echo Checking dependencies...
pip install -r requirements.txt --quiet
echo.

echo Starting FastAPI backend...
echo Backend will run on: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.

uvicorn app.main:app --reload --reload-dir app --host 0.0.0.0 --port 8000

pause
