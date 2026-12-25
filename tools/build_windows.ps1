#requires -Version 5.1
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'restore_asset_parts.ps1') -Target Godot
$ProgressPreference = 'SilentlyContinue'
$version = '4.8.stable.official.6b1d9928d'
$release = 'https://github.com/godotengine/godot-builds/releases/download/4.8-stable'
$editor = 'Godot_v4.8-stable_win64'
$install = Join-Path $env:LOCALAPPDATA 'CSCS\Godot\4.8.stable'
# SHA512-SUMS.txt from the official 4.8-stable release
$editorHash = '77434f7784af1cdec189904028a8ba1fe491c101d95eed480f9fe09d960eb33c06bd1115b03f5ad70a644315973b869296eb1cc9b8be45940b0acce4a0dd9b7a'
$templateHash = '1a9f118018565249d83751c9278940b08c1c00bf5c02951a55741a122cefed497fe7178832ec3818b3887f7adab03b0e4f07b0526080325292d2a08679f7e307'
Add-Type -AssemblyName System.IO.Compression.FileSystem

function Install-ArchiveFiles($name, $hash, $destination, $entries) {
    $temp = [IO.Path]::GetTempFileName()
    try {
        Write-Host "正在下载 $name ..."
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $client = New-Object Net.WebClient
        try { $client.DownloadFile("$release/$name", $temp) } finally { $client.Dispose() }
        if ((Get-FileHash -LiteralPath $temp -Algorithm SHA512).Hash -ne $hash) {
            throw "$name SHA-512 校验失败，未安装。"
        }
        $zip = [IO.Compression.ZipFile]::OpenRead($temp)
        try {
            [void][IO.Directory]::CreateDirectory($destination)
            foreach ($entry in $entries) {
                $item = $zip.GetEntry($entry)
                if (!$item) { throw "压缩包缺少 $entry" }
                $target = Join-Path $destination $item.Name
                $partial = "$target.$PID.tmp"
                try {
                    [IO.Compression.ZipFileExtensions]::ExtractToFile($item, $partial, $true)
                    Move-Item -LiteralPath $partial -Destination $target -Force
                } finally {
                    if (Test-Path -LiteralPath $partial) { Remove-Item -LiteralPath $partial -Force }
                }
            }
        } finally { $zip.Dispose() }
    } finally { Remove-Item -LiteralPath $temp -Force }
}

function Test-Editor($exe) {
    if (!$exe -or !(Test-Path -LiteralPath $exe -PathType Leaf)) { return $false }
    try {
        $reported = & $exe --version 2>$null
        return ($LASTEXITCODE -eq 0 -and $reported -contains $version)
    } catch { return $false }
}

function Find-Editor {
    $cached = Join-Path $install "$editor.exe"
    $candidates = @($env:GODOT_BIN, $cached)
    $candidates += @(Get-Command -Name 'godot.exe',"$editor.exe" -CommandType Application -All -ErrorAction SilentlyContinue | ForEach-Object { $_.Source })
    foreach ($exe in $candidates) {
        if (Test-Editor $exe) { return (Get-Item -LiteralPath $exe).FullName }
    }
    Install-ArchiveFiles "$editor.exe.zip" $editorHash $install @("${editor}_console.exe", "$editor.exe")
    if (!(Test-Editor $cached)) { throw "无法启动 Godot $version" }
    return $cached
}

function Invoke-GodotBuild {
    & $godot --headless --path . @args | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "Godot 运行失败 ($LASTEXITCODE) $args" }
}

Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$godot = Find-Editor
Write-Host "Godot $version  $godot"
$editorDir = Split-Path -Parent $godot
$data = Join-Path $env:APPDATA 'Godot'
foreach ($marker in '_sc_', '._sc_') {
    if (Test-Path -LiteralPath (Join-Path $editorDir $marker)) {
        $data = Join-Path $editorDir 'editor_data'
    }
}
$templates = Join-Path $data 'export_templates\4.8.stable'
$required = @('windows_release_x86_64.exe','windows_debug_x86_64.exe')
foreach ($file in $required) {
    if (!(Test-Path -LiteralPath (Join-Path $templates $file) -PathType Leaf)) {
        Install-ArchiveFiles 'Godot_v4.8-stable_export_templates.tpz' $templateHash $templates @(
            'templates/windows_debug_x86_64.exe','templates/windows_debug_x86_64_console.exe',
            'templates/windows_release_x86_64_console.exe','templates/windows_release_x86_64.exe')
        break
    }
}

[void][IO.Directory]::CreateDirectory((Join-Path $PWD 'build/windows-x64'))
Write-Host '正在导入资源并检查雪原城区...'
Invoke-GodotBuild --import
Invoke-GodotBuild --script res://tests/winter_build.gd
Write-Host '正在导出 Windows x64 ...'
$output = 'build/windows-x64/CSCS.exe'
Invoke-GodotBuild --export-release 'Windows Desktop' $output
if (!(Test-Path -LiteralPath $output -PathType Leaf)) { throw '未生成 CSCS.exe' }
Write-Host "编译完成 $(Resolve-Path -LiteralPath $output)"
