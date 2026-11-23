@echo off
title PROJECT ORACLE - Backend Server
color 0B

echo ========================================
echo  PROJECT ORACLE - Backend Server
echo ========================================
echo.

cd /d "%~dp0"

echo Checking if virtual environment exists...
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate
    echo.
    echo Starting Backend on port 8000...
    echo API Documentation: http://localhost:8000/docs
    echo Health Check: http://localhost:8000/health
    echo.
    python -m uvicorn app.main:app --reload --reload-dir app --host 0.0.0.0 --port 8000
) else (
    echo.
    echo ERROR: Virtual environment not found!
    echo.
    echo Please run SETUP.bat first to install dependencies.
    echo.
    echo If you want to run without venv, use:
    echo   python -m uvicorn app.main:app --reload --reload-dir app --host 0.0.0.0 --port 8000
    echo.
    pause
    exit /b 1
)
