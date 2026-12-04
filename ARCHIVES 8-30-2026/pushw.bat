@echo off
setlocal EnableExtensions
title QuackSink Archive Push

REM Always run from the folder containing this BAT file.
pushd "%~dp0" >nul
if errorlevel 1 (
    echo ERROR: Cannot open the archive folder.
    pause
    exit /b 1
)

REM Find the Git repository root from this archive folder.
for /f "delims=" %%R in ('git rev-parse --show-toplevel 2^>nul') do set "REPO_ROOT=%%R"
if not defined REPO_ROOT (
    echo ERROR: This folder is not inside a Git repository.
    popd
    pause
    exit /b 1
)

pushd "%REPO_ROOT%" >nul
if errorlevel 1 (
    echo ERROR: Cannot open the Git repository root.
    popd
    pause
    exit /b 1
)

REM Do not accidentally mix previously staged work into this archive push.
git diff --cached --quiet
if errorlevel 1 (
    echo ERROR: Git already has staged changes.
    echo Nothing was committed or pushed. Review the staged files first:
    git --no-pager diff --cached --name-status
    popd
    popd
    pause
    exit /b 1
)

echo.
echo Scanning the complete local ARCHIVES 8-30-2026 folder...
echo New files, changed files, and deletions will be included.
echo W-PPR runtime ARCHIVES are INCLUDED.
echo Only installed dependencies and Python cache files are excluded.
echo.

REM Keep your normal line-ending conversion; silence only the safe-CRLF warning for this add operation.
REM Exclude generated dependency/cache folders, but do NOT exclude W-PPR ARCHIVES.
git -c core.safecrlf=false add -A -- "ARCHIVES 8-30-2026" ^
  ":(exclude,glob)ARCHIVES 8-30-2026/**/node_modules/**" ^
  ":(exclude,glob)ARCHIVES 8-30-2026/**/__pycache__/**" ^
  ":(exclude,glob)ARCHIVES 8-30-2026/**/*.pyc"
if errorlevel 1 (
    echo ERROR: Git could not stage the archive changes.
    popd
    popd
    pause
    exit /b 1
)

REM If there is no staged difference, there is nothing to commit or push.
git diff --cached --quiet
if not errorlevel 1 (
    echo No new or changed archive files to push.
    popd
    popd
    pause
    exit /b 0
)

echo Files being included in this push:
git --no-pager diff --cached --name-status
echo.
echo Change summary:
git --no-pager diff --cached --stat
echo.

git commit -m "Add/update archive files"
if errorlevel 1 (
    echo ERROR: Commit failed. Nothing was pushed.
    popd
    popd
    pause
    exit /b 1
)

git push
if errorlevel 1 (
    echo ERROR: Push failed. The local commit remains in your repository.
    popd
    popd
    pause
    exit /b 1
)

echo.
echo SUCCESS: Archive changes committed and pushed.
popd
popd
pause
exit /b 0
