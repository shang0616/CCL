@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Rebuild, then use only these temporary native tools and the fixed sources.
if "%~2"=="" exit /b 2
if exist "%~2" exit /b 2
set "src=%~dp0"
set "root=%~dp0..\forge"
set "seed=%~f1"
if not exist "%seed%" exit /b 2
mkdir "%~2" || exit /b 2
pushd "%~2" || exit /b 2
set "PATH="
call "%root%\rebuild.cmd" "%seed%" build || goto failed
call "%root%\handoff.cmd" build decisions || goto failed
copy /b "build\view.cclng"+"%root%\main.cut"+"%src%head.cclng" head.parts >nul || goto failed
".\build\join.exe" < head.parts > head.cclng || goto failed
".\build\forge.exe" < head.cclng > head.exe || goto failed
".\build\inspect.exe" < head.exe > head.layout || goto failed
".\build\forge.exe" < "%src%directory.cclng" > directory.exe || goto failed
".\build\inspect.exe" < directory.exe > directory.layout || goto failed
for %%m in (view observe) do (
    copy /b "%root%\%%m.cclng"+"%src%gate.cclng" "gate-%%m.cclng" >nul || goto failed
    ".\build\forge.exe" < gate-%%m.cclng > gate-%%m.exe || goto failed
    ".\build\inspect.exe" < gate-%%m.exe > gate-%%m.layout || goto failed
)
copy /b "%src%zero.ints" zero.ints >nul || goto failed
copy /b "%src%step.cmd" step.cmd >nul || goto failed
echo built isolated local session tools
popd
exit /b 0
:failed
echo build failed, do not use incomplete output 1>&2
popd
exit /b 1
