@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Use only the local compiler image and the supplied trusted sources.
rem The caller specifies a new directory. Failed attempts are kept separately.
if "%~2"=="" exit /b 2
if not exist "%~1" exit /b 2
if exist "%~2" exit /b 2
set "seed=%~f1"
set "src=%~dp0"
set "app=%~dp0..\examples"
mkdir "%~2" || exit /b 2
pushd "%~2" || exit /b 2
set "PATH="
"%seed%" < "%src%inspect.cclng" > inspect.exe || goto failed
".\inspect.exe" < inspect.exe > inspect.layout || goto failed
"%seed%" < "%src%compiler.cclng" > first.exe || goto failed
".\inspect.exe" < first.exe > first.layout || goto failed
"%SystemRoot%\System32\fc.exe" /b "%seed%" first.exe > compare.log || goto failed
".\first.exe" < "%src%compiler.cclng" > forge.exe || goto failed
".\inspect.exe" < forge.exe > forge.layout || goto failed
"%SystemRoot%\System32\fc.exe" /b first.exe forge.exe >> compare.log || goto failed
"%SystemRoot%\System32\fc.exe" /b "%seed%" forge.exe >> compare.log || goto failed
".\forge.exe" < "%src%join.cclng" > join.exe || goto failed
".\inspect.exe" < join.exe > join.layout || goto failed
type "%app%\relay\main.cclng" "%src%advance.cut" "%app%\chuzhi\live.cclng" > live.parts 2>live.inputs || goto failed
type "%app%\sensebook\main.cclng" "%src%main.cut" "%app%\chuzhi\desk.cclng" > desk.parts 2>desk.inputs || goto failed
".\join.exe" < live.parts > live.cclng || goto failed
".\join.exe" < desk.parts > desk.cclng || goto failed
".\forge.exe" < live.cclng > live.exe || goto failed
".\forge.exe" < desk.cclng > desk.exe || goto failed
for %%m in (view observe) do (
    type live.cclng "%src%main.cut" "%src%%%m.cclng" "%src%batch.cclng" > %%m.parts 2>%%m.inputs || goto failed
    ".\join.exe" < %%m.parts > %%m.cclng || goto failed
    ".\forge.exe" < %%m.cclng > %%m.exe || goto failed
)
".\forge.exe" < "%app%\relay\main.cclng" > relay.exe || goto failed
for %%m in (relay live desk view observe) do (
    ".\inspect.exe" < %%m.exe > %%m.layout || goto failed
)
".\relay.exe" < "%app%\relay\start.ints" > step.ints || goto failed
echo verified generations and built applications
popd
exit /b 0
:failed
echo build failed, do not use incomplete output 1>&2
popd
exit /b 1
