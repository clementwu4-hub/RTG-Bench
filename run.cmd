@echo off
setlocal
python -I -B -S "%~dp0start.py"
if errorlevel 1 (
  echo Could not start. Check that Python 3.10 is on PATH.
  pause
  exit /b 1
)
