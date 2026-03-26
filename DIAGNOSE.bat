@echo off
title Wandercraft - Diagnosis
color 1F
echo.
echo  ============================================
echo   WANDERCRAFT - Diagnosis Tool
echo  ============================================
echo.

:: ── 1. Check Python ──────────────────────────────────────────────────────────
echo  [1/4] Checking Python...

python --version >nul 2>&1
if not errorlevel 1 (
    echo       OK - "python" command works
    set PYTHON=python
    goto :checkpip
)

py --version >nul 2>&1
if not errorlevel 1 (
    echo       OK - "py" command works
    set PYTHON=py
    goto :checkpip
)

echo       FAIL - Python not found in PATH!
echo.
echo       Fix: Uninstall Python and reinstall from https://www.python.org
echo       During install, CHECK the box "Add Python to PATH"
echo.
pause
exit /b 1

:checkpip
echo.

:: ── 2. Check pip ─────────────────────────────────────────────────────────────
echo  [2/4] Checking pip...
%PYTHON% -m pip --version >nul 2>&1
if errorlevel 1 (
    echo       FAIL - pip is not working
    echo       Try: %PYTHON% -m ensurepip --upgrade
) else (
    echo       OK - pip works
)
echo.

:: ── 3. Install Flask ─────────────────────────────────────────────────────────
echo  [3/4] Installing Flask, ReportLab, Pillow...
%PYTHON% -m pip install flask reportlab pillow
echo.

:: ── 4. Test Flask import ─────────────────────────────────────────────────────
echo  [4/4] Testing Flask import...
%PYTHON% -c "import flask; import reportlab; import PIL; print('All imports OK!')"
if errorlevel 1 (
    echo       FAIL - import error above. See message above.
) else (
    echo       All packages installed correctly.
)

echo.
echo  ============================================
echo   Diagnosis complete.
echo   If all 4 steps show OK, run START.bat
echo   If any step failed, copy this window and
echo   send it to Sophie for help.
echo  ============================================
echo.
pause
