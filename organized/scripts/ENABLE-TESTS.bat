@echo off
title PROJECT ORACLE - Enable test runs
cd /d "%~dp0"

echo Checking Docker...
where docker >nul 2>&1
if errorlevel 1 (
    echo Docker is not installed.
    echo Install Docker Desktop from https://www.docker.com/products/docker-desktop/ then run this file again.
    start https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)

docker info >nul 2>&1
if errorlevel 1 (
    echo Docker is installed but not running. Opening Docker Desktop...
    start "" "%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
    echo Wait until Docker Desktop says "Engine running", then press any key.
    pause
    docker info >nul 2>&1
    if errorlevel 1 (
        echo Docker is still not running. Try again after it starts.
        pause
        exit /b 1
    )
)

echo Building the sandbox image (first time takes 1-2 minutes)...
docker build -t oracle-sandbox-python:latest -f sandbox\Dockerfile.python sandbox
if errorlevel 1 (
    echo Image build failed. Check your internet connection and try again.
    pause
    exit /b 1
)

echo Turning on SANDBOX_ENABLED in backend\.env ...
powershell -NoProfile -Command "$p='backend\.env'; $c=Get-Content $p; if ($c -match '^SANDBOX_ENABLED=') { $c=$c -replace '^SANDBOX_ENABLED=.*','SANDBOX_ENABLED=true' } else { $c+= 'SANDBOX_ENABLED=true' }; Set-Content $p $c"

echo.
echo Test runs are enabled. Restart the app with STOP-APP.bat then START-APP.bat.
pause
