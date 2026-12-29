@echo off
powershell.exe -NoProfile -File "%~dp0tools\playground.ps1"
if errorlevel 1 (
    echo CCL did not start. See the error and build log path above.
    pause
    exit /b 1
)
