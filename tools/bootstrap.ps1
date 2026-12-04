$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$downloadRoot = Join-Path $projectRoot '.tools\downloads'
$env:RUSTUP_HOME = Join-Path $projectRoot '.tools\rustup'
$env:CARGO_HOME = Join-Path $projectRoot '.tools\cargo'
$env:PATH = (Join-Path $env:CARGO_HOME 'bin') + ';' + $env:PATH
$version = '1.100.1'
$hostTriple = 'x86_64-pc-windows-gnu'
if (-not (Get-Command gcc -ErrorAction SilentlyContinue)) { throw 'GNU linker gcc must be available. This script does not install system packages.' }
New-Item -ItemType Directory -Force -Path $downloadRoot | Out-Null
$rustup = Join-Path $env:CARGO_HOME 'bin\rustup.exe'
if (-not (Test-Path -LiteralPath $rustup)) {
    $url = "https://static.rust-lang.org/rustup/dist/$hostTriple/rustup-init.exe"
    $installer = Join-Path $downloadRoot 'rustup-init.exe'
    Invoke-WebRequest -Uri $url -OutFile $installer
    $expected = ((Invoke-WebRequest -Uri ($url + '.sha256')).Content -split '\s+')[0]
    if ((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected.ToLowerInvariant()) { throw 'Installer checksum mismatch' }
    & $installer -y --no-modify-path --profile minimal --default-host $hostTriple --default-toolchain $version
    if ($LASTEXITCODE -ne 0) { throw 'Rust installation failed' }
}
& $rustup toolchain install "$version-$hostTriple" --profile minimal --component rustfmt
if ($LASTEXITCODE -ne 0) { throw 'Toolchain setup failed' }
& $rustup default "$version-$hostTriple"
Push-Location $projectRoot
try {
    $information = & (Join-Path $env:CARGO_HOME 'bin\rustc.exe') -vV
    if (-not ($information -contains "host: $hostTriple")) { throw 'Incorrect Rust host ABI' }
    $information
    & (Join-Path $env:CARGO_HOME 'bin\cargo.exe') build --locked
    if ($LASTEXITCODE -ne 0) { throw 'Rust build/link verification failed' }
    & (Join-Path $projectRoot 'target\debug\ccl.exe') run examples/en/statistics.ccl
    if ($LASTEXITCODE -ne 0) { throw 'Rust executable smoke test failed' }
} finally { Pop-Location }
