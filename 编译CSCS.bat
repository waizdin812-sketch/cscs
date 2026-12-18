@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "tools\build_windows.ps1"
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo [错误] 编译失败，请检查上面的错误信息。
popd
if /i not "%~1"=="--no-pause" pause
exit /b %RESULT%
