@echo off
title PROJECT ORACLE - Launcher
color 0A

echo ========================================
echo  PROJECT ORACLE - Auto Start
echo ========================================
echo.
echo [1/5] Checking Python...

where python >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python first.
    pause
    exit /b 1
)
python --version
echo     Python: OK

echo.
echo [2/5] Checking Node.js...

where node >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found! Please install Node.js first.
    pause
    exit /b 1
)
node --version
echo     Node.js: OK

echo.
echo [3/5] Checking Backend Dependencies...

cd /d "%~dp0..\..\backend"
if not exist "venv\Scripts\activate.bat" (
    echo.
    echo ERROR: Backend virtual environment not found!
    echo Please run SETUP.bat first to install dependencies.
    echo.
    pause
    exit /b 1
)
echo     Backend venv: OK

echo.
echo [4/5] Starting Backend Server...
echo     Port: 8000
echo     API Docs: http://localhost:8000/docs

start "PROJECT ORACLE - Backend" cmd /k "cd /d "%~dp0..\..\backend" && call venv\Scripts\activate && python -m uvicorn app.main:app --reload --reload-dir app --host 0.0.0.0 --port 8000"

echo     Backend starting...
echo     Waiting for backend to initialize...
timeout /t 8 /nobreak > nul

echo.
echo [5/5] Starting Frontend Server...
echo     Port: 5173
echo     Local URL:   http://localhost:5173
echo     Tailscale:   http://100.120.224.35:5173

cd /d "%~dp0..\..\frontend"
if not exist "node_modules\@fontsource\unbounded" (
    echo     Installing new frontend packages...
    call npm install
)
start "PROJECT ORACLE - Frontend" cmd /k "cd /d "%~dp0..\..\frontend" && npm run dev -- --host 0.0.0.0"

echo     Frontend starting...
timeout /t 10 /nobreak > nul

echo.
echo ========================================
echo  Opening Browser...
echo ========================================
echo.
echo     Frontend: http://localhost:5173
echo     Tailscale: http://100.120.224.35:5173
echo     Backend:  http://localhost:8000
echo     API Docs: http://localhost:8000/docs
echo.
echo     Login: admin@oracle.local
echo     Password: admin123
echo.

start http://localhost:5173

echo ========================================
echo  All Services Started!
echo ========================================
echo.
echo To stop servers:
echo   - Run STOP-APP.bat
echo   - Or close the Backend and Frontend windows
echo   - Or press CTRL+C in each window
echo.
echo ========================================
pause
