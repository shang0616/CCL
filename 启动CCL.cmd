@echo off
if "%~1"=="" (
    echo CCL command line. Enter a source path for a local run, or press Enter to exit.
    powershell.exe -NoProfile -File "%~dp0tools\core.ps1" -Prompt
) else (
    powershell.exe -NoProfile -File "%~dp0tools\core.ps1"
    if errorlevel 1 exit /b 1
    "%~dp0target\seed\ccl.exe" %*
)
exit /b %errorlevel%
