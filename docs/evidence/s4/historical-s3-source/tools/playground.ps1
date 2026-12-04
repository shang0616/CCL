$ErrorActionPreference = 'Stop'
$workspace = Split-Path -Parent $PSScriptRoot
$compiler = Join-Path $workspace 'target/debug/ccl.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    & (Join-Path $PSScriptRoot 'cargo.ps1') build --locked
    if ($LASTEXITCODE -ne 0) { throw 'CCL build failed. See the build output.' }
}
$pythonw = Get-Command pythonw.exe -ErrorAction Stop
$script = Join-Path $PSScriptRoot 'playground.py'
Start-Process -FilePath $pythonw.Source -ArgumentList ('"' + $script + '"') -WorkingDirectory $workspace -WindowStyle Hidden
