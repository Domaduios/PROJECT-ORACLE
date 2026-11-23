@echo off
echo ========================================
echo  PROJECT ORACLE - Starting Frontend
echo ========================================
echo.

cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo Installing dependencies...
    npm install
)

echo Starting React frontend...
echo Frontend will run on: http://localhost:5173
echo.

npm run dev

pause
