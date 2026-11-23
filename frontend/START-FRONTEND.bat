@echo off
title PROJECT ORACLE - Frontend Server
color 0E

echo ========================================
echo  PROJECT ORACLE - Frontend Server
echo ========================================
echo.
echo Starting Frontend on port 5173...
echo URL: http://localhost:5173
echo.

cd /d "%~dp0"
npm run dev
