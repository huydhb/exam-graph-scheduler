@echo off
setlocal
cd /d "%~dp0.."
if not exist "Source\frontend\node_modules\.bin\vite.cmd" (
  echo Install frontend dependencies first. See README.md.
  pause
  exit /b 1
)
if not exist "Source\backend\.venv\Scripts\python.exe" (
  echo Create backend .venv and install requirements first. See README.md.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-dev.ps1" %*
if errorlevel 1 pause
