# External Windows verifier, run with PowerShell 7. The source ZIP has no tool images.
param([Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$watch=[Diagnostics.Stopwatch]::StartNew()
$files=@(
    'seed/base.hpp','seed/model.hpp','seed/front.hpp','seed/run.hpp','seed/cli.hpp',
    'seed/session.hpp','seed/main.cpp','seed/layout.cclng','seed/build.ps1',
    'locales/registry.json','examples/relay/main.cclng','examples/sensebook/main.cclng',
    'examples/chuzhi/desk.cclng','examples/chuzhi/live.cclng')
$extra=@('seed/check.ps1','examples/relay/start.ints','启动CCL.cmd','启动初知.cmd','tools/core.ps1')
$cc=Split-Path -Parent (Get-Command g++.exe -CommandType Application|Select-Object -First 1).Source
$env:PATH="$cc;$PSHOME;$env:SystemRoot\System32;$env:SystemRoot\System32\WindowsPowerShell\v1.0;$env:SystemRoot"
foreach($v in 'CARGO_HOME','RUSTUP_HOME','RUSTC','CARGO','PYTHONHOME','PYTHONPATH','CPATH','CPLUS_INCLUDE_PATH','LIBRARY_PATH','GCC_EXEC_PREFIX'){
    # An empty GCC_EXEC_PREFIX redirects the driver. Remove it instead.
    if(Test-Path -LiteralPath "Env:$v"){Remove-Item -LiteralPath "Env:$v"}
}
if(Get-Command cargo,rustc,python,python3,py -ErrorAction SilentlyContinue){throw 'foreign tool in path'}
function Get-Digest($path){(Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant()}
$log=[ordered]@{platform=[Environment]::OSVersion.VersionString;path=$env:PATH;inputs=[ordered]@{};
    builds=@();passed=$false}
try{
    foreach($rel in ($files+$extra)){
        $new="$dir\source\$rel"
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $new))
        [IO.File]::Copy("$root\$rel",$new)
        $log.inputs[$rel]=Get-Digest $new
    }
    [IO.Compression.ZipFile]::CreateFromDirectory("$dir\source","$dir\source.zip")
    $log.zip=Get-Digest "$dir\source.zip"
    foreach($n in 1,2){
        if($watch.Elapsed.TotalSeconds -gt 350){throw 'budget'}
        $tree="$dir\restore$n"
        [IO.Compression.ZipFile]::ExtractToDirectory("$dir\source.zip",$tree)
        $copies=@(Get-ChildItem $tree -Recurse -File)
        if($copies.Count -ne $log.inputs.Count -or (Test-Path "$tree\target")){throw 'unexpected contents'}
        foreach($rel in $log.inputs.Keys){if((Get-Digest "$tree\$rel") -ne $log.inputs[$rel]){throw 'zip changed'}}
        $bin="$tree\target\seed"
        Push-Location $tree
        try{
            $t=[Diagnostics.Stopwatch]::StartNew()
            & powershell.exe -NoProfile -File tools/core.ps1 -Rebuild -Check
            if($LASTEXITCODE){throw "clean build $n"}
            $elapsed=$t.ElapsedMilliseconds
            $build=Get-Content "$bin\build.json" -Raw -Encoding utf8|ConvertFrom-Json
            if($build.sources.PSObject.Properties.Name.Count -ne $files.Count){throw 'bad build manifest'}
            foreach($rel in $files){if($build.sources.$rel -ne $log.inputs[$rel]){throw "wrong input $rel"}}
            $stamp=(Get-Item "$bin\build.json").LastWriteTimeUtc
            $demo=(& .\启动初知.cmd --demo | Out-String)
            if($LASTEXITCODE -or !$demo.Contains('预览  |XY')){throw 'application entry'}
            $layout=(& .\启动CCL.cmd rebuild|ConvertFrom-Json)
            if($LASTEXITCODE -or !$layout.verified -or (Get-Item "$bin\build.json").LastWriteTimeUtc -ne $stamp){throw 'startup or cache'}
            $imports=@(& objdump.exe -p "$bin\ccl.exe" | ForEach-Object {if($_ -match 'DLL Name: (\S+)'){$Matches[1]}})
            if(!$imports.Count -or ($imports|Where-Object {$_ -notmatch '^(api-ms-win-crt-[\w-]+|kernel32|normaliz|bcrypt|msvcrt)\.dll$'})){throw 'review imports'}
            $result=Get-Content "$bin\check-*\result.json" -Raw -Encoding utf8|ConvertFrom-Json
            $digest=Get-Digest "$bin\ccl.exe"
            if(!$result.passed -or $result.images.'ccl.exe' -ne $digest -or $result.images.'chuzhi.exe' -ne $digest -or
              (Get-Digest "$bin\chuzhi.exe") -ne $digest -or $build.sha256 -ne $digest){throw 'artifact mismatch'}
            $log.builds+=[ordered]@{sha256=$digest;build_check_ms=$elapsed;calls=$result.calls.Count;imports=$imports;
                entry_demo=$demo;cached=$true;bytes=(Get-Item "$bin\ccl.exe").Length}
            [IO.File]::Copy((Get-Item "$bin\check-*\result.json").FullName,"$dir\check$n.json")
        }finally{Pop-Location}
    }
    if($log.builds[0].sha256 -ne $log.builds[1].sha256){throw 'non-identical images'}
    # Deliberately break a compiler input only in the disposable second extraction.
    [IO.File]::AppendAllText("$tree\seed\layout.cclng","`nmissing-body`n")
    $reject=& "$tree\启动初知.cmd" --demo 2>&1 | Out-String
    $log.invalid_source=[ordered]@{exit=$LASTEXITCODE;output=$reject}
    if(!$log.invalid_source.exit -or !$reject.Contains('layout bootstrap failed') -or $reject.Contains('预览')){throw 'invalid source not rejected'}
    $log.passed=$true
}finally{
    $log.elapsed_ms=$watch.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 9|Set-Content "$dir\result.json" -Encoding utf8NoBOM
    Write-Output "passed=$($log.passed) ms=$($log.elapsed_ms)"
}
