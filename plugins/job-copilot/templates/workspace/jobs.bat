@echo off
rem jobs.bat = search and open the CSV.   jobs.bat auto = unattended, nothing opened.
cd /d "%~dp0"
if not exist venv\Scripts\python.exe (
  echo venv missing - run setup_env.bat once.
  exit /b 1
)
if /i "%~1"=="auto" (venv\Scripts\python.exe jobs.py --auto) else (venv\Scripts\python.exe jobs.py)
set "RC=%ERRORLEVEL%"
if /i not "%~1"=="auto" pause
exit /b %RC%
