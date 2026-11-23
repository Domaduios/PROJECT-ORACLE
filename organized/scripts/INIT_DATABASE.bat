@echo off
title PROJECT ORACLE - Database Initialization
color 0D

echo ========================================
echo  PROJECT ORACLE - Database Init
echo ========================================
echo.
echo This will create the database and admin user.
echo.
pause

cd /d "%~dp0backend"

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate
    python init_db.py
    deactivate
) else (
    python init_db.py
)

echo.
pause
