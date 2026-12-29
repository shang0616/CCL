@echo off
setlocal
python -B -X utf8 "%~dp0experiments\desk\console.py"
if errorlevel 1 pause
