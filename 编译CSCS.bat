@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0"

set "GODOT_CMD="
if not "%GODOT_BIN%"=="" if exist "%GODOT_BIN%" set "GODOT_CMD=%GODOT_BIN%"
if not defined GODOT_CMD for /f "delims=" %%G in ('where godot.exe 2^>nul') do if not defined GODOT_CMD set "GODOT_CMD=%%G"
if not defined GODOT_CMD for /f "delims=" %%G in ('where godot 2^>nul') do if not defined GODOT_CMD set "GODOT_CMD=%%G"

if not defined GODOT_CMD (
    echo [错误] 找不到 Godot。请安装 Godot 4.4.1，并将 godot.exe 加入 PATH。
    echo 也可以先设置 GODOT_BIN 为 godot.exe 的完整路径，再双击本脚本。
    goto :fail
)

for /f "delims=" %%V in ('"%GODOT_CMD%" --version 2^>nul') do set "GODOT_VERSION=%%V"
if not "%GODOT_VERSION%"=="4.4.1.stable.official.49a5bc7b6" (
    echo [错误] 当前找到的 Godot 版本为 "%GODOT_VERSION%"。
    echo 此项目使用 Godot 4.4.1，请安装匹配版本并设置 GODOT_BIN。
    goto :fail
)

set "TEMPLATE_DIR=%APPDATA%\Godot\export_templates\4.4.1.stable"
if not exist "%TEMPLATE_DIR%\windows_release_x86_64.exe" (
    echo [错误] 未找到 Godot 4.4.1 的 Windows x64 导出模板。
    echo 请在 Godot 编辑器中安装 4.4.1 导出模板。
    echo 检查位置：%TEMPLATE_DIR%
    goto :fail
)

if not exist "build\windows-x64" mkdir "build\windows-x64"
echo 正在导入资源并检查雪原城区...
"%GODOT_CMD%" --headless --path "%CD%" --import
if errorlevel 1 goto :fail
"%GODOT_CMD%" --headless --path "%CD%" --script res://tests/winter_build.gd
if errorlevel 1 (
    echo [错误] 雪原城区生成失败，已停止导出。请检查上方脚本及资源错误。
    goto :fail
)
echo 正在导出 Windows x64 版本，请稍候...
"%GODOT_CMD%" --headless --path "%CD%" --export-release "Windows Desktop" "build/windows-x64/CSCS.exe"
if errorlevel 1 (
    echo [错误] 导出失败。请检查 Godot 输出中的错误信息。
    goto :fail
)
if not exist "build\windows-x64\CSCS.exe" (
    echo [错误] Godot 已退出，但没有生成 CSCS.exe。
    goto :fail
)

echo.
echo 编译完成：%CD%\build\windows-x64\CSCS.exe
echo.
pause
popd
exit /b 0

:fail
echo.
pause
popd
exit /b 1
