# Optional external S0 comparison. Neither executable is built or modified here.
param([Parameter(Mandatory)]$Candidate,[Parameter(Mandatory)]$Reference,[Parameter(Mandatory)]$Out)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$old=(Resolve-Path $Reference).Path
$new=(Resolve-Path $Candidate).Path
$rows=@()
$clock=[Diagnostics.Stopwatch]::StartNew()
function Invoke-Probe([string]$app,[string[]]$options){
    $si=[Diagnostics.ProcessStartInfo]::new($app)
    $si.WorkingDirectory=$root
    $si.CreateNoWindow=$true
    $si.UseShellExecute=$false
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardOutput=$si.RedirectStandardError=$true
    $si.StandardOutputEncoding=$si.StandardErrorEncoding=[Text.UTF8Encoding]::new($false)
    foreach($a in $options){$si.ArgumentList.Add($a)}
    $pr=[Diagnostics.Process]::Start($si)
    $o=$pr.StandardOutput.ReadToEndAsync()
    $e=$pr.StandardError.ReadToEndAsync()
    if(!$pr.WaitForExit(12000)){$pr.Kill($true);throw 'limit'}
    $rc=$pr.ExitCode
    $pr.Dispose()
    if(!$o.Result){throw "No output: $options $($e.Result)"}
    $j=[Text.Json.JsonDocument]::Parse([string]$o.Result,[Text.Json.JsonDocumentOptions]::new())
    try {
        $parsed=$j.RootElement
        if($options[0] -eq 'emit-ir'){
            if($rc){return "reject:"+$parsed.GetProperty('diagnostic').GetProperty('code').GetString()}
            $bytes=[Text.Json.JsonSerializer]::SerializeToUtf8Bytes($parsed,[Text.Json.JsonElement])
            return [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes))
        }
        $v=ConvertFrom-Json -InputObject $o.Result -AsHashtable
        if($v.diagnostic){return "reject:"+$v.diagnostic.code}
        return [ordered]@{exit=$rc;fault=$v.fault.code;line=$v.fault.input.line;steps=$v.stats.steps;output=$v.output;peak=$v.stats.peak_bytes;events=$v.stats.resource_events;live=$v.stats.live_bytes;copies=$v.stats.explicit_copy_elements}
    }finally{$j.Dispose()}
}
$files=@(Get-ChildItem "$root/examples" -Recurse -File -Include '*.ccl','*.cclng'|Sort-Object FullName)
$files+=Get-Item "$root/seed/layout.cclng"
foreach($file in $files){
    if($clock.Elapsed.TotalSeconds -gt 480){throw 'time budget'}
    $name=[IO.Path]::GetRelativePath($root,$file.FullName).Replace('\','/')
    $flags=@($name,'--no-project','--json')
    if ($name.StartsWith("examples/zh-CN/")){$flags+=@('--locale','zh-CN')}
    $ir=@('emit-ir')+$flags+'--canonical'
    $a=Invoke-Probe $old $ir
    $b=Invoke-Probe $new $ir
    $row=[ordered]@{path=$name;source=(Get-FileHash $file.FullName).Hash;prior=$a;candidate=$b;match=($a -ceq $b -and $a -ne 'reject:E_CLI')}
    if($name -match '^examples/(en|zh-CN|relay|bound-input)/' -or $name -eq 'seed/layout.cclng'){
        $run=@('run')+$flags
        if ($name -match '/bound-input/'){$run+=@('--input','examples/bound-input/numbers.txt')}
        if ($name -match '/relay/'){$run+=@('--input','examples/relay/start.ints','--steps','1500000')}
        if ($name -eq 'seed/layout.cclng'){$run+=@('--input','examples/bound-input/numbers.txt')}
        $row.priorRun=Invoke-Probe $old $run
        $row.newRun=Invoke-Probe $new $run
        $row.match=$row.match -and (($row.priorRun|ConvertTo-Json -Depth 8 -Compress) -ceq ($row.newRun|ConvertTo-Json -Depth 8 -Compress))
    }
    if(!$row.match){Write-Output "$name $a $b"}
    $rows+=$row
}
$failed=@($rows|Where-Object {!$_.match})
[ordered]@{reference=(Get-FileHash $old).Hash;candidate=(Get-FileHash $new).Hash;elapsed_ms=$clock.ElapsedMilliseconds;all=$rows.Count;run=@($rows|Where-Object {$_.priorRun}).Count;failures=$failed.Count;rows=$rows} |
    ConvertTo-Json -Depth 9 | Set-Content "$dir\comparison.json" -Encoding utf8NoBOM
Write-Output "comparisons $($rows.Count) failed $($failed.Count)"
if ($failed.Count -or @($rows|Where-Object {$_.prior -match '^[A-F0-9]{64}$'}).Count -lt 100 -or
    @($rows|Where-Object {$_.priorRun.steps -gt 0}).Count -lt 18) {exit 1}
