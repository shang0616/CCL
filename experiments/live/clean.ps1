# A new source tree with an explicit allowlist. Run in a fresh PowerShell 7 process.
param([Parameter(Mandatory)][string]$Out)
$ErrorActionPreference = 'Stop'
$project = (Resolve-Path "$PSScriptRoot\..\..").Path
$dir = (New-Item -ItemType Directory -Path $Out).FullName
$source = Join-Path $dir 'src'
$env:CARGO_HOME = "$project\.tools\cargo"
$env:RUSTUP_HOME = "$project\.tools\rustup"
$rust = "$env:RUSTUP_HOME\toolchains\1.100.1-x86_64-pc-windows-gnu\bin"
$gnu = Split-Path -Parent (Get-Command gcc.exe -CommandType Application | Select-Object -First 1).Source
$env:PATH = "$rust;$gnu;$env:SystemRoot\System32;$env:SystemRoot;$env:SystemRoot\System32\WindowsPowerShell\v1.0"
if (Get-Command python,python3,py -ErrorAction SilentlyContinue) { throw 'Non-isolated tool path' }
$paths = @('Cargo.toml','Cargo.lock','rust-toolchain.toml','compiler/*.rs','runtime/*.rs','locales/registry.json',
    'examples/relay/main.cclng','examples/relay/start.ints','examples/sensebook/main.cclng',
    'examples/chuzhi/*.rs','examples/chuzhi/*.cclng','examples/en/*.ccl','examples/zh-CN/*.ccl',
    'examples/bound-input/*.cclng','examples/bound-input/numbers.txt','experiments/validation/ir_json_probe.rs',
    'docs/evidence/relay/direct-01/*.ints','tests/*.rs','tools/core.ps1')
$files = [ordered]@{}
foreach ($pattern in $paths) {
    $items = @(Get-ChildItem -Path "$project\$pattern" -File)
    if (!$items.Count) { throw "No source for $pattern" }
    foreach ($f in $items) {
        $name = [IO.Path]::GetRelativePath($project,$f.FullName).Replace('\','/')
        $files[$name] = (Get-FileHash -LiteralPath $f.FullName).Hash.ToLowerInvariant()
        $dest = Join-Path $source $name
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $dest))
        [IO.File]::Copy($f.FullName,$dest)
    }
}
[ordered]@{path=$env:PATH; source_files=$files; rustc=(& rustc -V); cargo=(& cargo -V); gcc=(& gcc -dumpmachine)} |
    ConvertTo-Json -Depth 4 | Set-Content "$dir\sources.json" -Encoding utf8NoBOM
Push-Location $source
try {
    & powershell.exe -NoProfile -File tools/core.ps1 -Check
    if ($LASTEXITCODE) { throw "Offline build/test failed" }
    foreach ($exe in 'ccl.exe','examples\chuzhi.exe') {
        $path = "target\core\release\$exe"
        $imports = @(& objdump.exe -p $path | Select-String 'DLL Name' | ForEach-Object { $_.Line.Trim() })
        if ($LASTEXITCODE -or !$imports.Count -or ($imports -match 'python|libgcc|libwinpthread')) { throw "Unexpected import: $imports" }
        Write-Output "$exe $((Get-FileHash $path).Hash)"
        Write-Output $imports
    }
} finally { Pop-Location }
