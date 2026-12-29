# Keep the build in a child process so its restricted path cannot leak to the caller.
param([switch]$Check, [switch]$Prompt, [switch]$Rebuild)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$bin = Join-Path $root 'target\seed'
$opts = @('-Out', $bin)
if (!$Rebuild) { $opts += '-Reuse' }
$modules = $env:PSModulePath
try {
    # cmd may pass incompatible PowerShell 7 modules to Windows PowerShell.
    $env:PSModulePath = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\Modules"
    & powershell.exe -NoProfile -File "$root\seed\build.ps1" @opts
} finally { $env:PSModulePath = $modules }
if ($LASTEXITCODE -ne 0) { throw 'Core build failed. Refusing to start an older executable.' }
if ($Check) {
    & pwsh.exe -NoProfile -File "$root\seed\check.ps1" -Bin $bin
    if ($LASTEXITCODE -ne 0) { throw 'Core checks failed' }
}
if ($Prompt) {
    while ($true) {
        $file = (Read-Host 'CCL file').Trim().Trim('"')
        if (!$file) { break }
        & "$bin\ccl.exe" run $file --no-project
    }
}
