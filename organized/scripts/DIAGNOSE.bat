@echo off
title PROJECT ORACLE - Complete Diagnostic
color 0B

echo ========================================
echo  PROJECT ORACLE - Diagnostic Tool
echo ========================================
echo.
echo This will test EVERYTHING and help identify issues.
echo.
pause

echo.
echo [1/10] Checking Python...
where python >nul 2>&1
if errorlevel 1 (
    echo     ❌ Python NOT found
    echo     Install from: https://python.org
    set /a ERRORS+=1
) else (
    python --version
    echo     ✅ Python OK
)

echo.
echo [2/10] Checking Node.js...
where node >nul 2>&1
if errorlevel 1 (
    echo     ❌ Node.js NOT found
    echo     Install from: https://nodejs.org
    set /a ERRORS+=1
) else (
    node --version
    echo     ✅ Node.js OK
)

echo.
echo [3/10] Checking Git...
where git >nul 2>&1
if errorlevel 1 (
    echo     ❌ Git NOT found - Git clone will NOT work!
    echo     Download from: https://git-scm.com
    set /a ERRORS+=1
) else (
    git --version
    echo     ✅ Git OK
)

echo.
echo [4/10] Checking Backend Virtual Environment...
if exist "backend\venv\Scripts\python.exe" (
    echo     ✅ Virtual environment exists
) else (
    echo     ❌ Virtual environment NOT found
    echo     Run SETUP.bat to create it
    set /a ERRORS+=1
)

echo.
echo [5/10] Checking Backend Dependencies...
if exist "backend\venv\Scripts\python.exe" (
    cd backend
    call venv\Scripts\activate
    python -c "import fastapi, uvicorn, sqlalchemy" 2>nul
    if errorlevel 1 (
        echo     ❌ Some dependencies missing
        set /a ERRORS+=1
    ) else (
        echo     ✅ Core dependencies OK
    )
    deactivate
    cd ..
) else (
    echo     ⚠️  Cannot check - venv not found
)

echo.
echo [6/10] Checking Frontend Dependencies...
if exist "frontend\node_modules" (
    echo     ✅ node_modules exists
) else (
    echo     ❌ node_modules NOT found
    echo     Run SETUP.bat to install
    set /a ERRORS+=1
)

echo.
echo [7/10] Checking Database...
if exist "backend\oracle.db" (
    echo     ✅ Database file exists
) else (
    echo     ⚠️  Database not initialized
    echo     Run INIT_DATABASE.bat
)

echo.
echo [8/10] Checking Storage Directory...
if not exist "backend\storage" (
    echo     Creating storage directory...
    mkdir "backend\storage"
    mkdir "backend\storage\uploads"
)
echo     ✅ Storage directory OK

echo.
echo [9/10] Checking Configuration Files...
if exist "backend\.env" (
    echo     ✅ Backend .env exists
) else (
    echo     ⚠️  Backend .env missing
)
if exist "frontend\.env" (
    echo     ✅ Frontend .env exists
) else (
    echo     ⚠️  Frontend .env missing (will use defaults)
)

echo.
echo [10/10] Testing Git Clone (if Git is available)...
where git >nul 2>&1
if not errorlevel 1 (
    echo     Testing with a small public repo...
    if exist "test_clone" rmdir /s /q "test_clone"
    git clone --depth 1 https://github.com/octocat/Hello-World.git test_clone >nul 2>&1
    if errorlevel 1 (
        echo     ❌ Git clone FAILED
        echo     Check your internet connection
        set /a ERRORS+=1
    ) else (
        echo     ✅ Git clone works!
        rmdir /s /q "test_clone"
    )
) else (
    echo     ⚠️  Skipped - Git not installed
)

echo.
echo ========================================
echo  Diagnostic Complete
echo ========================================
echo.

if defined ERRORS (
    echo ❌ Found %ERRORS% issue(s)
    echo.
    echo RECOMMENDED ACTIONS:
    echo.
    if not exist "backend\venv\Scripts\python.exe" (
        echo 1. Run SETUP.bat to install dependencies
    )
    where git >nul 2>&1
    if errorlevel 1 (
        echo 2. Install Git from https://git-scm.com
        echo    ^(Required for Git clone feature^)
    )
    if not exist "backend\oracle.db" (
        echo 3. Run INIT_DATABASE.bat to create database
    )
    echo.
    echo After fixing, run this diagnostic again.
) else (
    echo ✅ ALL CHECKS PASSED!
    echo.
    echo You're ready to start the application.
    echo Run START-APP.bat to launch.
)

echo.
pause
