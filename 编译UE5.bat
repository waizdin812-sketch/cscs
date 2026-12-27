@echo off
setlocal DisableDelayedExpansion
set "UE_56_ROOT=D:\Application\ue5.6.1\UE_5.6"
pushd "%~dp0" || exit /b 1
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%CD%\UE5_demo\Tools\BuildWindows.ps1" 
set "rc=%errorlevel%"
popd
pause
exit /b %rc%
