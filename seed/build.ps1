# Build from an explicit allowlist, never link to an old compiler or generated IR.
param([Parameter(Mandatory)][string]$Out, [switch]$Dev, [switch]$Reuse)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$bin = [IO.Path]::GetFullPath($Out)
[void][IO.Directory]::CreateDirectory($bin)
$cc = (Get-Command g++.exe -CommandType Application | Select-Object -First 1).Source
$env:PATH = "$(Split-Path -Parent $cc);$env:SystemRoot\System32;$env:SystemRoot"
if (Get-Command cargo,rustc,python,python3,py -ErrorAction SilentlyContinue) { throw 'unexpected tool in build path' }
$items = [ordered]@{registry='locales/registry.json';layout='seed/layout.cclng';relay='examples/relay/main.cclng';sense='examples/sensebook/main.cclng';live='examples/chuzhi/live.cclng';desk='examples/chuzhi/desk.cclng'}
$inputs = [ordered]@{}
$header = "#pragma once`nnamespace bundle {`n"
foreach($key in $items.Keys) {
    $path = Join-Path $root $items[$key]
    $inputs[$items[$key]] = (Get-FileHash -LiteralPath $path).Hash
    $text = [IO.File]::ReadAllText($path,[Text.UTF8Encoding]::new($false,$true))
    if ($text.Contains(')CCL"')) { throw "unsafe raw delimiter" }
    $header += 'constexpr const char* '+$key+'=R"CCL('+$text+')CCL";'+[char]10
    if((Get-FileHash -LiteralPath $path).Hash -ne $inputs[$items[$key]]){throw 'changed input'}
}
$native=@('base.hpp','model.hpp','front.hpp','run.hpp','cli.hpp','session.hpp','main.cpp')
foreach($name in ($native+'build.ps1')){
    $file=Join-Path $PSScriptRoot $name
    $inputs["seed/$name"]=(Get-FileHash -LiteralPath $file).Hash
}
$flags=@('-std=c++20','-Wall','-Wextra','-municode','-ffp-contract=off','-fno-fast-math','-finput-charset=UTF-8','-fexec-charset=UTF-8','-static','-Wl,--no-insert-timestamp','-Wl,--stack,16777216','-s')
if($Dev){$flags+='-O0'}else{$flags+='-O2'}
$driver=(Get-FileHash -LiteralPath $cc).Hash
function Test-LocalBuild {
    try {
        $old=[IO.File]::ReadAllText("$bin\build.json") | ConvertFrom-Json
        if(!$old.layout.verified -or $driver -ne $old.driver -or ($old.flags -join ' ') -ne ($flags -join ' ')){return $false}
        foreach($key in $inputs.Keys){if($inputs[$key] -ne $old.sources.$key){return $false}}
        foreach($name in 'ccl.exe','chuzhi.exe'){
            if((Get-FileHash -LiteralPath "$bin\$name").Hash -ne $old.sha256){return $false}
        }
        return $true
    }catch{return $false}
}
if($Reuse -and (Test-LocalBuild)){return}
$work=Join-Path $bin ('work-'+[guid]::NewGuid())
[void][IO.Directory]::CreateDirectory($work)
[IO.File]::WriteAllText("$work\sources.hpp",$header+'}'+[char]10,[Text.UTF8Encoding]::new($false))
foreach($name in $native){
    [IO.File]::Copy("$PSScriptRoot\$name","$work\$name")
    if((Get-FileHash -LiteralPath "$work\$name").Hash -ne $inputs["seed/$name"]){throw 'changed source'}
}
Push-Location $work
try{
    & $cc @flags main.cpp -o ccl.exe -lnormaliz -lbcrypt
    if ($LASTEXITCODE) { throw "seed compilation failed" }
    $image = & .\ccl.exe rebuild
    if ($LASTEXITCODE -or !($image | ConvertFrom-Json).verified) { throw 'layout bootstrap failed' }
    $hash=(Get-FileHash .\ccl.exe).Hash
    foreach($key in $inputs.Keys){if((Get-FileHash -LiteralPath "$root\$key").Hash -ne $inputs[$key]){throw 'source changed during build'}}
    foreach($name in 'ccl.exe','chuzhi.exe'){
        [IO.File]::Copy("$work\ccl.exe","$bin\$name",$true)
        if((Get-FileHash -LiteralPath "$bin\$name").Hash -ne $hash){throw 'publication mismatch'}
    }
    $info=[ordered]@{sources=$inputs;path=$env:PATH;driver=$driver;tool=(& $cc -dumpfullversion);target=(& $cc -dumpmachine);flags=$flags;sha256=$hash;layout=($image|ConvertFrom-Json)}
    [IO.File]::WriteAllText("$bin\build.json",($info|ConvertTo-Json -Depth 9),[Text.UTF8Encoding]::new($false))
}finally{Pop-Location}
# Remove only the explicit temporary inputs we created, keep failed builds for diagnosis.
foreach($name in 'base.hpp','model.hpp','front.hpp','run.hpp','cli.hpp','session.hpp','sources.hpp','main.cpp','ccl.exe'){
    [IO.File]::Delete("$work\$name")
}
[IO.Directory]::Delete($work)
