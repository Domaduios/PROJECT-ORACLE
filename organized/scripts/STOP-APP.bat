@echo off
title PROJECT ORACLE - Stop
echo Stopping PROJECT ORACLE (only its own Backend and Frontend windows)...
taskkill /FI "WINDOWTITLE eq PROJECT ORACLE - Backend*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq PROJECT ORACLE - Frontend*" /T /F >nul 2>&1
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":8000 " ^| findstr LISTENING') do taskkill /PID %%p /T /F >nul 2>&1
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":5173 " ^| findstr LISTENING') do taskkill /PID %%p /T /F >nul 2>&1
echo Done.
timeout /t 2 >nul
