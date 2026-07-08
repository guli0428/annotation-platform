@echo off
chcp 65001 >nul
title Annotation Platform Launcher

echo ================================================
echo   Annotation Platform Launcher
echo ================================================
echo.

set "BASE_DIR=%~dp0"
set "BACKEND_DIR=%BASE_DIR%backend"
set "FRONTEND_DIR=%BASE_DIR%admin-frontend"

echo [INFO] Checking directories...

if not exist "%BACKEND_DIR%" (
    echo [ERROR] Backend directory not found: %BACKEND_DIR%
    pause
    exit /b 1
)

if not exist "%FRONTEND_DIR%" (
    echo [ERROR] Frontend directory not found: %FRONTEND_DIR%
    pause
    exit /b 1
)

if not exist "%BACKEND_DIR%\venv" (
    echo [ERROR] Virtual environment not found. Please run: cd backend && python -m venv venv
    pause
    exit /b 1
)

echo [OK] Directory check passed

echo.
echo [START] Starting backend service...
start "Backend - Flask" cmd /k cd /d "%BACKEND_DIR%" ^&^& venv\Scripts\python.exe app.py

echo [WAIT] Waiting 3 seconds...
timeout /t 3 /nobreak >nul

echo.
echo [START] Starting frontend service...
start "Frontend - Vite" cmd /k cd /d "%FRONTEND_DIR%" ^&^& npm run dev

echo.
echo ================================================
echo   [OK] All services started!
echo ================================================
echo   Frontend: http://localhost:3000
echo   Backend:  http://localhost:5000
echo ================================================
echo   Press any key to close launcher...
echo ================================================
pause >nul
