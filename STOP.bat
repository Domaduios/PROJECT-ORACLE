@echo off
title PROJECT ORACLE - Stop Services
color 0C

echo ========================================================
echo   PROJECT ORACLE - Stopping Services
echo ========================================================
echo.

echo Stopping Backend (port 8000)...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8000" ^| find "LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo Stopping Frontend (port 5173)...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":5173" ^| find "LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo ========================================================
echo   All Services Stopped!
echo ========================================================
echo.

timeout /t 3 /nobreak
