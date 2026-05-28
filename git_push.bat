@echo off
rem Git push helper for Windows
rem Usage: git_push.bat <github-repo-url> "commit message"
rem Example: git_push.bat https://github.com/username/repo.git "Initial commit"

if "%1"=="" (
  echo Usage: %~nx0 ^<repo-url^> ^"commit message^"
  exit /b 1
)

set REPO_URL=%1
shift
if "%~1"=="" (
  set COMMIT_MSG=Update project
) else (
  set COMMIT_MSG=%~1
)

where git >nul 2>&1
if errorlevel 1 (
  echo Git is not installed or not in PATH.
  echo Please install Git from https://git-scm.com/download/win and rerun.
  exit /b 1
)

cd /d "%~dp0"

if not exist .git (
  git init
)

git add .

git commit -m "%COMMIT_MSG%"

git branch -M main

git remote remove origin 2>nul

git remote add origin %REPO_URL%

git push -u origin main
