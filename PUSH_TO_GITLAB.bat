@echo off
title Wandercraft Quote Generator — Push to GitLab
color 0A
cd /d "%~dp0"

echo.
echo =====================================================
echo   WANDERCRAFT QUOTE GENERATOR — PUSH TO GITLAB
echo =====================================================
echo.

REM --- Check if git is installed ---
git --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Git is not installed or not in PATH.
    echo.
    echo Please download and install Git from:
    echo   https://git-scm.com/download/win
    echo.
    echo After installing, run this file again.
    pause
    exit /b 1
)

echo [OK] Git found.
echo.

REM --- Initialize git repo if needed ---
if not exist ".git" (
    echo [INFO] Initializing git repository...
    git init
    git branch -M main
    echo.
)

REM --- Check remote ---
git remote get-url origin >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] No GitLab remote configured yet.
    echo.
    echo Please paste your GitLab repository URL below.
    echo It looks like: https://gitlab.com/YOUR_USERNAME/wandercraft-quote-generator.git
    echo.
    set /p GITLAB_URL="GitLab URL: "
    echo.
    git remote add origin "%GITLAB_URL%"
    if %errorlevel% neq 0 (
        color 0C
        echo [ERROR] Could not set remote URL. Please check the URL and try again.
        pause
        exit /b 1
    )
    echo [OK] Remote set to: %GITLAB_URL%
) else (
    for /f "tokens=*" %%i in ('git remote get-url origin') do set CURRENT_REMOTE=%%i
    echo [OK] Remote: %CURRENT_REMOTE%
)

echo.

REM --- Stage all files ---
echo [INFO] Staging files...
git add .
echo [OK] Files staged.
echo.

REM --- Commit ---
echo [INFO] Committing changes...
git commit -m "Add Tier 1 US vs Remote service descriptions" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Nothing new to commit, or already committed.
) else (
    echo [OK] Committed.
)
echo.

REM --- Set upstream and push ---
echo [INFO] Pushing to GitLab...
echo (You may be asked for your GitLab username and password/token)
echo.
git push -u origin main
if %errorlevel% neq 0 (
    echo.
    echo [INFO] Trying with 'master' branch instead...
    git push -u origin master
)

if %errorlevel% neq 0 (
    color 0C
    echo.
    echo =====================================================
    echo   PUSH FAILED
    echo =====================================================
    echo.
    echo Common fixes:
    echo.
    echo 1. WRONG PASSWORD: GitLab now requires a Personal Access Token
    echo    (not your regular password). Create one at:
    echo    https://gitlab.com/-/user_settings/personal_access_tokens
    echo    - Click "Add new token"
    echo    - Give it a name, set expiry, check "write_repository"
    echo    - Copy the token and use it as your password above
    echo.
    echo 2. WRONG URL: Check your GitLab repo URL is correct
    echo    Run this to check: git remote -v
    echo.
    echo 3. NEED TO PULL FIRST: Run this then try again:
    echo    git pull origin main --allow-unrelated-histories
    echo.
) else (
    color 0A
    echo.
    echo =====================================================
    echo   SUCCESS! Files pushed to GitLab.
    echo =====================================================
    echo.
    echo Render.com will now automatically redeploy your app.
    echo Wait about 2 minutes, then refresh your Render URL.
    echo.
)

pause
