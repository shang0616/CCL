# Optional stage zero only. It transports the bytes of compiler.cclng through
# the previous S0 integer binding. It never creates code, labels or PE fields.
param([Parameter(Mandatory)][string]$Seed,[Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$image=(Resolve-Path $Seed).Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$source="$dir\compiler.cclng"
[IO.File]::Copy("$PSScriptRoot\compiler.cclng",$source)
$bytes=[IO.File]::ReadAllBytes($source)
if($bytes.Length -lt 8 -or $bytes.Length -gt 69000){throw 'source length'}
$words=[Collections.Generic.List[long]]::new()
$words.Add(-$bytes.Length)
for($i=0;$i -lt $bytes.Length;$i+=7){
    $word=0L
    for($j=[Math]::Min($i+7,$bytes.Length)-1;$j -ge $i;$j--){$word=$word*256+$bytes[$j]}
    $words.Add($word)
}
[IO.File]::WriteAllLines("$dir\source.ints",[string[]]$words)
$argv=@('run','compiler.cclng','--no-project','--locale','en','--input','source.ints','--steps','400000000',
        '--quota-bytes','16000000','--output-bytes','4194304','--json')
$log=[ordered]@{seed=(Get-FileHash $image).Hash;source=(Get-FileHash $source).Hash;words=$words.Count;args=$argv;passed=$false}
$si=[Diagnostics.ProcessStartInfo]::new($image)
$si.WorkingDirectory=$dir
$si.UseShellExecute=$false
$si.CreateNoWindow=$true
$si.Environment.Clear()
$si.Environment['SystemRoot']=$env:SystemRoot
$si.Environment['PATH']=''
$si.RedirectStandardOutput=$si.RedirectStandardError=$true
foreach($v in $argv){$si.ArgumentList.Add($v)}
$timer=[Diagnostics.Stopwatch]::StartNew()
try {
    $p=[Diagnostics.Process]::Start($si)
    $o=$p.StandardOutput.ReadToEndAsync()
    $e=$p.StandardError.ReadToEndAsync()
    if(!$p.WaitForExit(85000)){$p.Kill($true);$p.WaitForExit()}
    $log.exit=$p.ExitCode
    $log.cpu_ms=$p.TotalProcessorTime.TotalMilliseconds
    $log.stderr=$e.Result
    $p.Dispose()
    [IO.File]::WriteAllText("$dir\execution.json",$o.Result)
    $r=ConvertFrom-Json -InputObject $o.Result
    $log.stats=$r.stats
    $log.failure=$r.fault ?? $r.diagnostic
    if($log.exit -or $r.fault -or $r.stats.live_bytes -ne 0 -or $r.output.Count -gt 524800){throw 'stage zero failed'}
    $exe=[byte[]]$r.output
    if($exe.Length -lt 1536 -or $exe[0] -ne 77 -or $exe[1] -ne 90){throw 'not a compiler'}
    [IO.File]::WriteAllBytes("$dir\forge.exe",$exe)
    $log.image=(Get-FileHash "$dir\forge.exe").Hash
    $log.passed=$true
} finally {
    $log.wall_ms=$timer.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 12|Set-Content "$dir\prime.json" -Encoding utf8NoBOM
    Write-Output "prime=$($log.passed) wall_ms=$($log.wall_ms) steps=$($log.stats.steps) image=$($log.image)"
}
