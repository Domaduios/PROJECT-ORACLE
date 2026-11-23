@echo off
title PROJECT ORACLE - Setup
color 0D

echo ========================================
echo  PROJECT ORACLE - First Time Setup
echo ========================================
echo.
echo This will install all dependencies.
echo This may take a few minutes...
echo.
pause

echo.
echo [1/2] Installing Backend Dependencies...
echo ========================================
cd /d "%~dp0backend"

echo.
echo Checking Python version...
python --version

if not exist "venv\" (
    echo.
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment!
        echo Make sure Python 3.9+ is installed.
        pause
        exit /b 1
    )
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate

echo.
echo Installing packages...
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo WARNING: Some packages may have failed to install.
    echo Trying with --break-system-packages flag...
    pip install -r requirements.txt --break-system-packages
)

deactivate

echo.
echo Backend dependencies installed!

echo.
echo [2/2] Installing Frontend Dependencies...
echo ========================================
cd /d "%~dp0frontend"

call npm install

echo.
echo Frontend dependencies installed!

echo.
echo ========================================
echo  Setup Complete!
echo ========================================
echo.
echo You can now run START-APP.bat to launch the application.
echo.
pause
