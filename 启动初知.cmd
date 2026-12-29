@echo off
setlocal
powershell.exe -NoProfile -File "%~dp0tools\core.ps1"
if errorlevel 1 exit /b 1
"%~dp0target\seed\chuzhi.exe" %*
exit /b %errorlevel%
