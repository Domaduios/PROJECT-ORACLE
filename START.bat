@echo off
setlocal
title PROJECT ORACLE - Launching Services
color 0A

echo ========================================================
echo   PROJECT ORACLE - Launching Services
echo ========================================================
echo.

REM 1. Check Python
echo [1/4] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python from https://python.org
    pause
    exit /b 1
)
python --version
echo       Python: OK
echo.

REM 2. Check Node.js
echo [2/4] Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found! Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)
node --version
echo       Node.js: OK
echo.

REM 3. Check and clean busy ports (8000 and 5173)
echo [3/4] Checking ports 8000 and 5173...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000" ^| findstr "LISTENING"') do (
    echo Freeing port 8000 PID %%a...
    taskkill /F /PID %%a >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":5173" ^| findstr "LISTENING"') do (
    echo Freeing port 5173 PID %%a...
    taskkill /F /PID %%a >nul 2>&1
)
echo       Ports: Ready
echo.

REM 4. Launch Backend and Frontend in separate windows
echo [4/4] Starting Backend and Frontend...
start "ORACLE-Backend" cmd /k "cd /d "%~dp0backend" && call venv\Scripts\activate.bat && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
start "ORACLE-Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo Waiting for servers to initialize...
timeout /t 3 /nobreak >nul

echo.
echo ========================================================
echo   PROJECT ORACLE - Mission Control Ready!
echo ========================================================
echo.
echo   Frontend:  http://localhost:5173
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo.
echo ========================================================
echo.

start http://localhost:5173

echo Press any key to exit this launcher window...
pause >nul
