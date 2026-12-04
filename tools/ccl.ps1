param([Parameter(ValueFromRemainingArguments=$true)][string[]]$CclArguments)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$env:RUSTUP_HOME = Join-Path $projectRoot '.tools\rustup'
$env:CARGO_HOME = Join-Path $projectRoot '.tools\cargo'
$env:PATH = (Join-Path $env:CARGO_HOME 'bin') + ';' + $env:PATH
Push-Location $projectRoot
try {
    & (Join-Path $env:CARGO_HOME 'bin\cargo.exe') run --locked --quiet -- @CclArguments
    $commandExit = $LASTEXITCODE
} finally { Pop-Location }
exit $commandExit
