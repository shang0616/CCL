@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Owner-selected paths only. No command line is read from a client frame.
set "bin=%~dp0"
set "PATH="
set "DIRCMD="
set "COPYCMD="
set "RANDOM="
if "%~2"=="" exit /b 2
if "%~1"=="init" goto init
set "role="
if "%~1"=="view" set "role=view"
if "%~1"=="observe" set "role=observe"
if "%~1"=="status" set "role=status"
if not defined role exit /b 2
if "%role%"=="status" goto read
if "%~3"=="" exit /b 2
set "client=%~f3"
if not exist "%client%" exit /b 2
:read
if not exist "%~f2\v0\head.ints" exit /b 2
pushd "%~f2" || exit /b 2
rem Independent cmd processes can draw the same pair. Only a successful
rem directory creation reserves a name. Never enter another attempt.
set "tries=0"
:reserve
set /a tries+=1 >nul
if %tries% GTR 32 goto failed
set "job=attempt-%RANDOM%-%RANDOM%-%tries%"
mkdir "%job%" 2>nul || goto reserve
dir /b /ad v* > "%job%\names" || goto failed
"%bin%directory.exe" < "%job%\names" > "%job%\index" || goto failed
set "head="
set /p "head=" < "%job%\index"
if not defined head goto failed
copy /b "v%head%\head.ints" "%job%\base" >nul || goto failed
copy /b "%job%\index"+"%job%\base" "%job%\indexed" >nul || goto failed
"%bin%head.exe" < "%job%\indexed" > "%job%\canonical" || goto failed
if "%role%"=="status" goto status
copy /b "%job%\canonical"+"%client%" "%job%\frame" >nul || goto failed
"%bin%decisions\%role%.exe" < "%job%\frame" > "%job%\proposal" || goto failed
copy /b "%job%\index"+"%job%\proposal"+"%job%\frame" "%job%\check" >nul || goto failed
"%bin%gate-%role%.exe" < "%job%\check" > "%job%\permit" || goto failed
set "next="
set /p "next=" < "%job%\permit"
if not defined next goto failed
if "%next%"=="0" goto reply
mkdir "pending-%job%" || goto failed
copy /b "%job%\proposal" "pending-%job%\head.ints" >nul || goto failed
"%SystemRoot%\System32\fc.exe" /b "%job%\proposal" "pending-%job%\head.ints" >nul || goto failed
"%SystemRoot%\System32\fc.exe" /b "%job%\base" "v%head%\head.ints" >nul || goto failed
ren "pending-%job%" "v%next%" >nul || goto uncertain
"%SystemRoot%\System32\fc.exe" /b "%job%\proposal" "v%next%\head.ints" >nul || goto uncertain
:reply
type "%job%\proposal" || goto uncertain
popd
exit /b 0
:status
type "%job%\canonical" || goto uncertain
popd
exit /b 0
:uncertain
echo no confirmed reply, read the current head and reconcile before retry 1>&2
popd
exit /b 3
:failed
echo rejected before publication, leave the directory for inspection 1>&2
popd
exit /b 2
:init
if exist "%~f2" exit /b 2
mkdir "%~f2" || exit /b 2
mkdir "%~f2\v0" || exit /b 2
copy /b "%bin%zero.ints" "%~f2\v0\head.ints" >nul || exit /b 2
exit /b 0
