@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PATH="
if exist g3.words exit /b 73
if exist g4.words exit /b 73
if exist task.words exit /b 73
if exist result.words exit /b 73
call :stage original.words assembler.ma g3
if errorlevel 1 exit /b 11
call :stage g3.words assembler.ma g4
if errorlevel 1 exit /b 12
call :stage g4.words reverse.ma task
if errorlevel 1 exit /b 13
call :stage task.words data.txt result
if errorlevel 1 exit /b 14
exit /b 0

:stage
if exist %3.status exit /b 74
.\guest.exe 6 65536 512 %1 %2 >%3.words 2>%3.status
if errorlevel 1 exit /b 71
set "receipt="
set /p "receipt="<%3.status
if not "%receipt:~0,2%"=="0 " exit /b 72
exit /b 0
