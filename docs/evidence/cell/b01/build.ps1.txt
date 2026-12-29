# Distribution only. Unpack the known Forge inputs, construct and verify a separate ready kit.
param([Parameter(Mandatory)][string]$Bundle,[Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$zip=(Resolve-Path $Bundle).Path
$kit="$dir\kit"
$parent=Get-Content "$root\docs\evidence\forge\h01\result.json" -Raw |ConvertFrom-Json -AsHashtable
$checked=Get-Content "$root\docs\evidence\forge\a02\result.json" -Raw |ConvertFrom-Json -AsHashtable
$w=[Diagnostics.Stopwatch]::StartNew()
$log=[ordered]@{parent=(Get-FileHash $zip).Hash;passed=$false;files=[ordered]@{};images=[ordered]@{};environment=@('SystemRoot','PATH=')}
try{
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$kit)
    $files=Get-ChildItem -File -Recurse $kit
    if($files.Count -ne $parent.files.Count){throw 'unexpected base kit'}
    foreach($file in $files){
        $key=[IO.Path]::GetRelativePath($kit,$file.FullName).Replace('\','/')
        if((Get-FileHash $file.FullName).Hash -ne $parent.files[$key]){throw "input drift $key"}
    }
    [void][IO.Directory]::CreateDirectory("$kit\cell")
    foreach($name in 'directory.cclng','head.cclng','gate.cclng','build.cmd','step.cmd','zero.ints','使用说明.txt'){
        [IO.File]::Copy("$root\cell\$name","$kit\cell\$name")
    }
    [IO.File]::Copy("$PSScriptRoot\contract.json","$kit\cell\contract.json")
    $si=[Diagnostics.ProcessStartInfo]::new("$env:SystemRoot\System32\cmd.exe")
    $si.WorkingDirectory=$kit
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.UseShellExecute=$false
    $si.CreateNoWindow=$true
    $si.RedirectStandardError=$si.RedirectStandardOutput=$true
    $si.Arguments='/d /a /c call .\cell\build.cmd .\forge.exe ..\native'
    $p=[Diagnostics.Process]::Start($si)
    try{
        $o=$p.StandardOutput.ReadToEndAsync()
        $e=$p.StandardError.ReadToEndAsync()
        if(!$p.WaitForExit(15000)){$p.Kill($true);$p.WaitForExit();throw 'build timeout'}
        $log.exit=$p.ExitCode
        $log.stdout=$o.Result
        $log.stderr=$e.Result
        if($log.exit){throw 'native build'}
    }finally{$p.Dispose()}
    foreach($kv in $checked.images.GetEnumerator()){
        if((Get-FileHash "$dir\native\build\$($kv.Key)").Hash -ne $kv.Value.sha256){throw "base changed $($kv.Key)"}
    }
    foreach($role in 'view','observe'){
        if((Get-FileHash "$dir\native\decisions\$role.exe").Hash -ne $parent.images[$role].hash){throw "conditional program drift $role"}
    }
    [void][IO.Directory]::CreateDirectory("$kit\ready\decisions")
    foreach($name in 'directory','head','gate-view','gate-observe','decisions/view','decisions/observe'){
        $log.images[$name]=@{sha256=(Get-FileHash "$dir\native\$name.exe").Hash;
            layout=@(Get-Content "$dir\native\$name.layout"|ForEach-Object {[int]$_})}
        [IO.File]::Copy("$dir\native\$name.exe","$kit\ready\$name.exe")
    }
    foreach($name in 'step.cmd','zero.ints'){[IO.File]::Copy("$dir\native\$name","$kit\ready\$name")}
    foreach($file in Get-ChildItem -Recurse -File $kit){
        $key=[IO.Path]::GetRelativePath($kit,$file.FullName).Replace('\','/')
        $log.files[$key]=(Get-FileHash $file.FullName).Hash
    }
    [IO.Compression.ZipFile]::CreateFromDirectory($kit,"$dir\CCL-Cell-win64.zip")
    $log.archive=(Get-FileHash "$dir\CCL-Cell-win64.zip").Hash
    $log.passed=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{
    $log.wall_ms=$w.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 8|Set-Content "$dir\build.json" -Encoding utf8NoBOM
    Write-Output "built=$($log.passed) wall_ms=$($log.wall_ms)"
}
