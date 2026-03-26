@echo off
title Wandercraft Quote Generator
color 17
echo.
echo  =============================================
echo   WANDERCRAFT - Quote Generator
echo  =============================================
echo.

:: ── Find Python ──────────────────────────────────────────────────────────────
set PYTHON=
for %%P in (python py python3) do (
    if not defined PYTHON (
        %%P --version >nul 2>&1
        if not errorlevel 1 set PYTHON=%%P
    )
)

if not defined PYTHON (
    echo  [ERROR] Python was not found on this computer.
    echo.
    echo  Please install Python from:
    echo  https://www.python.org/downloads/
    echo.
    echo  IMPORTANT: During installation, tick the box:
    echo  "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo  Found Python: %PYTHON%
echo.

:: ── Install / update dependencies ────────────────────────────────────────────
echo  Checking dependencies (flask, reportlab, pillow)...
%PYTHON% -m pip install flask reportlab pillow --quiet --disable-pip-version-check
if errorlevel 1 (
    echo.
    echo  [WARNING] Could not install some packages automatically.
    echo  Try running this command manually:
    echo      %PYTHON% -m pip install flask reportlab pillow
    echo.
    pause
)

echo  Dependencies OK.
echo.

:: ── Check port 5050 is free ───────────────────────────────────────────────────
netstat -ano | find "5050" | find "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo  [INFO] Port 5050 is already in use - the app may already be running.
    echo  Opening browser...
    start http://localhost:5050
    pause
    exit /b 0
)

:: ── Start server and open browser ────────────────────────────────────────────
echo  Starting server on http://localhost:5050
echo  (Keep this window open while you use the app. Close it to stop.)
echo.

:: Open browser after 3 seconds (gives Flask time to start)
start "" /b cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:5050"

:: Run Flask - errors will be visible in this window
%PYTHON% app.py

echo.
echo  [Server stopped]
pause
