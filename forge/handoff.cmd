@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Input is a successful local rebuild, output is a separate new directory.
if "%~2"=="" exit /b 2
if not exist "%~1\inspect.exe" exit /b 2
if exist "%~2" exit /b 2
set "bin=%~f1"
set "src=%~dp0"
mkdir "%~2" || exit /b 2
pushd "%~2" || exit /b 2
set "PATH="
for %%m in (view observe) do (
    type "%bin%\%%m.cclng" "%src%main.cut" "%src%handoff.cclng" > %%m.parts 2>%%m.inputs || goto failed
    "%bin%\join.exe" < %%m.parts > %%m.cclng || goto failed
    "%bin%\forge.exe" < %%m.cclng > %%m.exe || goto failed
    "%bin%\inspect.exe" < %%m.exe > %%m.layout || goto failed
)
popd
exit /b 0
:failed
echo handoff build failed, do not use partial files 1>&2
popd
exit /b 1
