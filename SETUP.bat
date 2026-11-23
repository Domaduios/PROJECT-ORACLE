@echo off
cls
echo.
echo ================================================
echo    PROJECT ORACLE - Initial Setup
echo ================================================
echo.

:: Check Python
echo [1/4] Checking Python...
python --version
if errorlevel 1 (
    echo.
    echo ERROR: Python not found!
    echo Please install Python 3.10+ from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo    Python: OK

:: Check Node.js
echo.
echo [2/4] Checking Node.js...
node --version
if errorlevel 1 (
    echo.
    echo ERROR: Node.js not found!
    echo Please install Node.js 18+ from: https://nodejs.org/
    pause
    exit /b 1
)
echo    Node.js: OK

:: Setup Backend
echo.
echo [3/4] Setting up Backend...
cd backend

:: Create virtual environment
if exist "venv" (
    echo Virtual environment already exists, skipping...
) else (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment!
        pause
        exit /b 1
    )
)

:: Activate and install dependencies
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install --upgrade pip
pip install -r requirements.txt

:: Initialize database
echo.
echo Initializing database...
python init_db.py

:: Run migrations
echo Running database migrations...
alembic upgrade head

cd ..

:: Setup Frontend
echo.
echo [4/4] Setting up Frontend...
cd frontend

:: Check if node_modules exists
if exist "node_modules" (
    echo Dependencies already installed, skipping...
) else (
    echo Installing Node.js dependencies...
    npm install
)

cd ..

:: Done
echo.
echo ================================================
echo    Setup Complete!
echo ================================================
echo.
echo Next steps:
echo   1. Configure .env file in backend folder (if needed)
echo   2. Run START.bat to launch the application
echo.
echo ================================================
pause
