#requires -Version 5.1
param([Parameter(Mandatory=$true)][ValidateSet('UE5','Godot')] [string]$Target)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$parts = Join-Path $root 'asset_parts'
$entries = Get-Content -LiteralPath (Join-Path $parts 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$district = 'UE5_demo/Content/RidgeData/DistrictSurfaces.bin'
if ($Target -eq 'UE5') {
    $localIndex = Join-Path $root 'UE5_demo/Content/RidgeData/DistrictSurfaces.parts.json'
    $entries = @($entries) + @(Get-Content -LiteralPath $localIndex -Raw -Encoding UTF8 | ConvertFrom-Json)
}
foreach ($entry in $entries) {
    if (($entry.path -like 'UE5_demo/*') -ne ($Target -eq 'UE5')) { continue }
    if ($entry.path -notmatch '^(UE5_demo/Content|assets/hd|island/world)/' -or $entry.path.Contains('..')) {
        throw "Invalid asset path: $($entry.path)"
    }
    $dest = Join-Path $root $entry.path
    if (Test-Path -LiteralPath $dest -PathType Leaf) { continue }
    $dir = Split-Path -Parent $dest
    [void][IO.Directory]::CreateDirectory($dir)
    $tmp = $dest + '.' + [Guid]::NewGuid().ToString('N') + '.partial'
    try {
        $out = [IO.File]::OpenWrite($tmp)
        try {
            foreach ($name in $entry.parts) {
                if ($name -notmatch '^[0-9a-f]{64}\.gz$') { throw "Invalid part name" }
                $source = if ($entry.path -eq $district) { $dir } else { $parts }
                $stream = [IO.File]::OpenRead((Join-Path $source $name))
                try {
                    $zip = [IO.Compression.GZipStream]::new($stream, [IO.Compression.CompressionMode]::Decompress)
                    try { $zip.CopyTo($out) } finally { $zip.Dispose() }
                } finally { $stream.Dispose() }
            }
        } finally { $out.Dispose() }
        if ((Get-Item -LiteralPath $tmp).Length -ne $entry.size -or
            (Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash -ne $entry.sha256) {
            throw "Failed asset integrity check: $dest"
        }
        [IO.File]::Move($tmp,$dest)
    } finally {
        if ([IO.File]::Exists($tmp)) { [IO.File]::Delete($tmp) }
    }
}
