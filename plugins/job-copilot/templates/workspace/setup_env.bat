@echo off
rem One-time setup: Python venv + pinned packages.
cd /d "%~dp0"
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python 3.10+ not found. Install it from https://www.python.org/downloads/ and run this again.
  exit /b 1
)
if not exist venv\Scripts\python.exe %PY% -m venv venv
if errorlevel 1 exit /b 1
venv\Scripts\python.exe -m pip install -q -r requirements.txt
if errorlevel 1 exit /b 1
echo Setup done. Run jobs.bat to search for jobs.
