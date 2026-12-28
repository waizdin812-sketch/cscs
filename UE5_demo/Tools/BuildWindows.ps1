#requires -Version 5.1
[CmdletBinding()]
param([switch]$Editor, [switch]$CheckOnly)

$ErrorActionPreference = 'Stop'
$projectDir = Split-Path -Parent $PSScriptRoot
if (-not $CheckOnly) { & (Join-Path (Split-Path -Parent $projectDir) 'tools/restore_asset_parts.ps1') -Target UE5 }
$project = Join-Path $projectDir 'Ridge.uproject'
$buildDir = Join-Path (Split-Path -Parent $projectDir) 'build\Ridge'
$pf86 = [Environment]::GetEnvironmentVariable('ProgramFiles(x86)')

function Test-RidgeEngine([string]$Root) {
    if (!$Root) { return $false }
    foreach ($item in 'Build/Build.version','Build/BatchFiles/Build.bat','Build/BatchFiles/RunUAT.bat',
                       'Binaries/Win64/UnrealEditor.exe','Binaries/Win64/UnrealEditor-Cmd.exe') {
        if (!(Test-Path -LiteralPath (Join-Path $Root "Engine/$item") -PathType Leaf)) { return $false }
    }
    $version = Get-Content -LiteralPath (Join-Path $Root 'Engine/Build/Build.version') -Raw | ConvertFrom-Json
    return ($version.MajorVersion -eq 5 -and $version.MinorVersion -eq 6)
}

function Find-RidgeEngine {
    $paths = @($env:UE_56_ROOT)
    $registry = Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.6' -ErrorAction SilentlyContinue
    $paths += $registry.InstalledDirectory
    $manifest = Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
    if (Test-Path -LiteralPath $manifest) {
        try {
            $data = Get-Content -LiteralPath $manifest -Raw -Encoding UTF8 | ConvertFrom-Json
            $paths += @($data.InstallationList | Where-Object AppName -eq 'UE_5.6' | ForEach-Object InstallLocation)
        } catch { Write-Warning '无法读取 Epic 启动器清单，将继续检查常见安装目录。' }
    }
    $paths += Join-Path $env:ProgramFiles 'Epic Games\UE_5.6'
    foreach ($p in $paths) {
        if (Test-RidgeEngine $p) { return $p }
    }
}

function Test-RidgeCompiler {
    $finder = Join-Path $pf86 'Microsoft Visual Studio\Installer\vswhere.exe'
    if (!(Test-Path -LiteralPath $finder)) { return $false }
    $installations = & $finder -products '*' -version '[17.8,18.0)' -property installationPath
    foreach ($path in $installations) {
        $tools = Join-Path $path 'VC\Tools\MSVC'
        foreach ($v in Get-ChildItem -LiteralPath $tools -Directory -ErrorAction SilentlyContinue) {
            if ($v.Name -match '^14\.\d+\.\d+$' -and [version]$v.Name -ge [version]'14.38.33130' -and
                (Test-Path -LiteralPath (Join-Path $v.FullName 'bin\Hostx64\x64\cl.exe'))) {
                Write-Host "MSVC $($v.Name)  $path"
                return $true
            }
        }
    }
    return $false
}

function Test-RidgeSdk {
    $kits = Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows Kits\Installed Roots' -ErrorAction SilentlyContinue
    $root = $kits.KitsRoot10
    if (!$root) { $root = Join-Path $pf86 'Windows Kits\10' }
    foreach ($sdk in Get-ChildItem -LiteralPath (Join-Path $root 'Include') -Directory -ErrorAction SilentlyContinue) {
        $v = $sdk.Name
        if ($v -match '^10\.0\.\d+\.0$' -and [version]$v -ge [version]'10.0.19041.0' -and
            (Test-Path -LiteralPath (Join-Path $root "Include\$v\um\Windows.h")) -and
            (Test-Path -LiteralPath (Join-Path $root "Lib\$v\um\x64\kernel32.lib")) -and
            (Test-Path -LiteralPath (Join-Path $root "bin\$v\x64\rc.exe"))) {
            Write-Host "Windows SDK $v"
            return $true
        }
    }
    return $false
}

function Install-RidgeCompiler {
    Write-Host '缺少 VS 2022 C++ 编译工具或 Windows SDK。也可在 Visual Studio Installer 中添加 MSVC v143 14.38 和 Windows 11 SDK 22621。'
    if ((Read-Host '下载并运行微软 Build Tools 2022 安装程序？需要管理员确认和数 GB 空间 [Y/N]') -ne 'Y') { return }
    $setup = Join-Path $env:TEMP ('vs_buildtools_' + [guid]::NewGuid().ToString('N') + '.exe')
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing -Uri 'https://aka.ms/vs/17/release/vs_buildtools.exe' -OutFile $setup
    $sig = Get-AuthenticodeSignature -FilePath $setup
    if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Microsoft Corporation(,|$)') {
        throw '微软安装程序签名验证失败，已停止。'
    }
    $options = @('--wait','--passive','--norestart','--add','Microsoft.VisualStudio.Workload.VCTools',
                 '--add','Microsoft.VisualStudio.Component.VC.14.38.17.8.x86.x64',
                 '--add','Microsoft.VisualStudio.Component.Windows11SDK.22621')
    $installer = Start-Process -FilePath $setup -ArgumentList $options -Wait -PassThru
    if ($installer.ExitCode -eq 3010) { throw '安装完成，请重启 Windows 后重新运行。' }
    if ($installer.ExitCode -ne 0) { throw "微软安装程序返回 $($installer.ExitCode)。请用 Visual Studio Installer 补装上述组件。" }
}

function Request-RidgeEngine {
    Write-Host '请选择 UE 5.6（推荐 5.6.1）。如果已装在其他位置，可直接粘贴安装目录，例如 D:\Epic\UE_5.6。'
    $path = (Read-Host '输入已安装的 UE 目录，或按回车打开 Epic 安装指引').Trim().Trim('"')
    if ($path) {
        if (!(Test-RidgeEngine $path)) { throw '该目录缺少 UE 5.6 Windows 编辑器或打包工具。' }
        return $path
    }
    $launcher = Join-Path $pf86 'Epic Games\Launcher\Portal\Binaries\Win64\EpicGamesLauncher.exe'
    if (Test-Path -LiteralPath $launcher) { Start-Process -FilePath $launcher }
    else { Start-Process 'https://www.unrealengine.com/download' }
    Write-Host '登录 Epic Games Launcher → 虚幻引擎 → 库 → 引擎版本旁的 + → 选择 5.6 并安装。'
    $null = Read-Host '安装完成后按回车重新检测，也可关闭窗口后再双击脚本'
    return Find-RidgeEngine
}

function Invoke-RidgeBuildStep([string]$Tool, [string[]]$Options) {
    Write-Host "运行 $Tool"
    # UBT can print hundreds of follow-up diagnostics from engine headers.
    # Keep streaming the build to the console and the transcript.
    $firstError = $null
    $projectError = $null
    & $Tool @Options | ForEach-Object {
        $line = [string]$_
        Write-Host $line
        if ($line -match '(?:\berror|错误)\s+(?:C|CS|D|LNK|RC|MSB)\d{3,5}\b|:\s*(?:fatal )?error\s*:') {
            if (!$firstError) { $firstError = $line }
            if (!$projectError -and $line -match '[/\\]Source[/\\]Ridge[/\\]') { $projectError = $line }
        }
    }
    $code = $LASTEXITCODE
    if ($code -ne 0) {
        if ($firstError) { Write-Host "首条编译错误  $firstError" -ForegroundColor Red }
        if ($projectError -and $projectError -ne $firstError) {
            Write-Host "首条 Ridge 源码错误  $projectError" -ForegroundColor Red
        }
        throw "构建工具退出码为 $code。完整日志保存在 $buildDir 。"
    }
}

function Complete-RidgeArchive([string]$Archive) {
    $win = Join-Path $Archive 'Windows'
    $exe = Join-Path $win 'Ridge.exe'
    $paks = Join-Path $win 'Ridge\Content\Paks'
    if (!(Test-Path -LiteralPath $exe -PathType Leaf) -or
        !(Get-ChildItem -LiteralPath $paks -Filter '*.pak' -File -ErrorAction SilentlyContinue)) {
        throw "未找到完整的 Ridge.exe 或游戏数据。请检查 $Archive"
    }
    $prefix = '@echo off' + [Environment]::NewLine + 'cd /d "%~dp0"' + [Environment]::NewLine
    $low = 'start "" "Ridge.exe" -d3d11 -windowed -ResX=1280 -ResY=720 -ExecCmds="r.Streaming.PoolSize 1024,r.Shadow.MaxResolution 1024,r.SSGI.Quality 1,r.SSR.Quality 0,r.VolumetricFog 0,stat fps,stat unit"'
    $fps = 'start "" "Ridge.exe" -windowed -ResX=1920 -ResY=1080 -ExecCmds="stat fps,stat unit"'
    Set-Content -LiteralPath (Join-Path $win '低配试玩.bat') -Value ($prefix + $low) -Encoding Ascii
    Set-Content -LiteralPath (Join-Path $win '显示帧率.bat') -Value ($prefix + $fps) -Encoding Ascii
    Write-Host "打包完成。双击 $exe 即可试玩。复制给其他电脑时请带上整个 Windows 文件夹。" -ForegroundColor Green
    return $win
}

function Start-RidgeWindows {
    if (![Environment]::Is64BitOperatingSystem -or $env:OS -ne 'Windows_NT') { throw '请在 64 位 Windows 上运行。' }
    foreach ($item in 'Ridge.uproject','Content/Ridge.umap','Source/Ridge.Target.cs','Source/RidgeEditor.Target.cs',
                       'Content/Patrol/SK_Patrol.uasset','Content/Patrol/SK_Patrol_Anim.uasset',
                       'Content/Sentry/SK_Sentry.uasset','Content/Sentry/SK_Sentry_Anim.uasset') {
        if (!(Test-Path -LiteralPath (Join-Path $projectDir $item))) { throw "缺少 $item，请完整解压工程。" }
    }
    try {
        Get-CimInstance Win32_VideoController | ForEach-Object { Write-Host "显卡  $($_.Name)" }
    } catch { Write-Warning '显卡查询失败，可在任务管理器的性能页查看。' }
    $engine = Find-RidgeEngine
    $compiler = Test-RidgeCompiler
    $sdk = Test-RidgeSdk
    if (!$engine) { Write-Host '未自动找到 UE 5.6。' }
    if ($CheckOnly) {
        Write-Host "引擎 $engine   编译器 $compiler   SDK $sdk"
        if (!$engine -or !$compiler -or !$sdk) { throw '环境尚未就绪。' }
        return
    }
    if (!$compiler -or !$sdk) { Install-RidgeCompiler }
    if (!$engine) { $engine = Request-RidgeEngine }
    if (!$engine) { throw '未找到 UE 5.6。自定义安装可设置 UE_56_ROOT 或重新运行并填写安装目录。' }
    if (!(Test-RidgeCompiler) -or !(Test-RidgeSdk)) { throw '请在 Visual Studio Installer 中补齐 VS 2022 C++ 工具和 SDK。' }
    $batch = Join-Path $engine 'Engine/Build/BatchFiles'
    Invoke-RidgeBuildStep (Join-Path $batch 'Build.bat') @('RidgeEditor','Win64','Development',"-Project=$project",'-WaitMutex')
    if ($Editor) {
        Start-Process -FilePath (Join-Path $engine 'Engine/Binaries/Win64/UnrealEditor.exe') -ArgumentList ('"' + $project + '"')
        return
    }
    $archive = Join-Path $buildDir (Get-Date -Format 'yyyyMMdd-HHmmss')
    $options = @('BuildCookRun',"-project=$project",'-noP4','-unattended','-nocompileeditor',
                 '-platform=Win64','-clientconfig=Development','-build','-cook','-map=/Game/Ridge',
                 '-stage','-pak','-iostore','-package','-prereqs','-archive',"-archivedirectory=$archive",'-utf8output')
    Invoke-RidgeBuildStep (Join-Path $batch 'RunUAT.bat') $options
    $win = Complete-RidgeArchive $archive
    try { Start-Process -FilePath explorer.exe -ArgumentList ('"' + $win + '"') }
    catch { Write-Warning "请手动打开 $win" }
}

if ($MyInvocation.InvocationName -ne '.') {
    $recording = $false
    try {
        $null = New-Item -Path $buildDir -ItemType Directory -Force
        $log = Join-Path $buildDir ('Ridge-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.log')
        $null = Start-Transcript -LiteralPath $log
        $recording = $true
        Write-Host "日志 $log"
        Start-RidgeWindows
    } catch {
        Write-Host $_.Exception.Message -ForegroundColor Red
        exit 1
    } finally {
        if ($recording) { $null = Stop-Transcript }
    }
}
