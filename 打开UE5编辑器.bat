@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%CD%\UE5_demo\Tools\BuildWindows.ps1" -Editor
set "rc=%errorlevel%"
popd
pause
exit /b %rc%
