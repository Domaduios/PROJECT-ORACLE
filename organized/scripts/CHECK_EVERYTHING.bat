@echo off
title PROJECT ORACLE - System Check
color 0E

echo ========================================
echo  PROJECT ORACLE - System Check
echo ========================================
echo.

set "ERRORS=0"
set "WARNINGS=0"

echo [1/8] Checking Python...
where python >nul 2>&1
if errorlevel 1 (
    echo     ❌ Python NOT found
    set /a ERRORS+=1
) else (
    python --version
    echo     ✅ Python OK
)

echo.
echo [2/8] Checking Node.js...
where node >nul 2>&1
if errorlevel 1 (
    echo     ❌ Node.js NOT found
    set /a ERRORS+=1
) else (
    node --version
    echo     ✅ Node.js OK
)

echo.
echo [3/8] Checking Backend Structure...
if exist "backend\app\main.py" (
    echo     ✅ Backend code OK
) else (
    echo     ❌ Backend code missing
    set /a ERRORS+=1
)

echo.
echo [4/8] Checking Backend Virtual Environment...
if exist "backend\venv\Scripts\activate.bat" (
    echo     ✅ Virtual environment exists
) else (
    echo     ⚠️  Virtual environment NOT found
    echo         Run SETUP.bat to create it
    set /a WARNINGS+=1
)

echo.
echo [5/8] Checking Backend Dependencies...
if exist "backend\venv\Scripts\python.exe" (
    cd backend
    call venv\Scripts\activate
    python -c "import uvicorn; print('     ✅ uvicorn:', uvicorn.__version__)" 2>nul || (
        echo     ❌ uvicorn NOT installed
        set /a ERRORS+=1
    )
    python -c "import fastapi; print('     ✅ fastapi:', fastapi.__version__)" 2>nul || (
        echo     ❌ fastapi NOT installed
        set /a ERRORS+=1
    )
    deactivate
    cd ..
) else (
    echo     ⚠️  Cannot check - venv not found
    set /a WARNINGS+=1
)

echo.
echo [6/8] Checking Frontend Structure...
if exist "frontend\package.json" (
    echo     ✅ Frontend code OK
) else (
    echo     ❌ Frontend code missing
    set /a ERRORS+=1
)

echo.
echo [7/8] Checking Frontend Dependencies...
if exist "frontend\node_modules" (
    echo     ✅ node_modules exists
) else (
    echo     ⚠️  node_modules NOT found
    echo         Run SETUP.bat to install
    set /a WARNINGS+=1
)

echo.
echo [8/8] Checking Database...
if exist "backend\oracle.db" (
    echo     ✅ Database file exists
) else (
    echo     ℹ️  Database not initialized yet
    echo         Will be created on first run
)

echo.
echo ========================================
echo  Check Complete
echo ========================================
echo.

if %ERRORS% EQU 0 if %WARNINGS% EQU 0 (
    echo ✅ ALL CHECKS PASSED!
    echo.
    echo You can now run START-APP.bat
) else (
    if %ERRORS% GTR 0 (
        echo ❌ %ERRORS% ERROR(S) FOUND
    )
    if %WARNINGS% GTR 0 (
        echo ⚠️  %WARNINGS% WARNING(S) FOUND
    )
    echo.
    echo Please fix the issues above before running.
    echo Run SETUP.bat if dependencies are missing.
)

echo.
pause
