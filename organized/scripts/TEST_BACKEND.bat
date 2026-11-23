@echo off
title Testing Backend Connection
color 0E

echo ========================================
echo  Testing Backend Connection
echo ========================================
echo.
echo Testing: http://localhost:8000/health
echo.

curl -X GET http://localhost:8000/health 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Backend is not responding!
    echo.
    echo Possible issues:
    echo 1. Backend not running
    echo 2. Port 8000 is blocked
    echo 3. uvicorn crashed
    echo.
) else (
    echo.
    echo SUCCESS: Backend is responding!
)

echo.
echo.
echo Testing: http://localhost:8000/api/v1/system/status (requires auth)
echo.

curl -X GET http://localhost:8000/api/v1/system/status 2>nul

echo.
echo.
echo ========================================
echo  Test Complete
echo ========================================
pause
