@echo off
title Test Git & Backend
color 0E

echo ========================================
echo  PROJECT ORACLE - Git & Backend Test
echo ========================================
echo.

cd /d "%~dp0backend"

if exist "venv\Scripts\python.exe" (
    call venv\Scripts\activate
    python test_git_backend.py
    deactivate
) else (
    echo ERROR: Virtual environment not found!
    echo Run SETUP.bat first.
    pause
    exit /b 1
)

pause
