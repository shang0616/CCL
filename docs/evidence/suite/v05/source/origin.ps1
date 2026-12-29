param([Parameter(Mandatory)][string]$Run,[string]$Reference='target\seed\ccl.exe')
. "$PSScriptRoot\support.ps1"
$policy=Get-Content 'experiments/suite/origin.json' -Raw|ConvertFrom-Json
$limit=$policy.limits
$previous=@(Get-ChildItem docs/evidence/suite/*/result.json|ForEach-Object {
    Get-Content -LiteralPath $_.FullName -Raw|ConvertFrom-Json
}|Where-Object {$_.experiment -eq $policy.id})
Confirm-Condition ($previous.Count -lt $limit.runs -and ($previous|Measure-Object wall_ms -Sum).Sum -lt 40000) 'origin budget'
function Get-Part([string]$name,[string]$before){
    $data=[IO.File]::ReadAllBytes("$homeDir\$name.cclng")
    $text=$utf8.GetString($data)
    Confirm-Condition ($text.Length -eq $data.Length -and $text.EndsWith("`n")) "source encoding $name"
    if(!$before){return $text}
    $edges=[regex]::Matches($text,"(?m)^fn $before\(")
    Confirm-Condition ($edges.Count -eq 1) "source splice $name"
    return $text.Substring(0,$edges[0].Index)
}
Open-Suite $Run 1 0
$log.experiment=$policy.id
try{
    $exe=(Resolve-Path -LiteralPath $Reference).Path
    $old=Get-Content docs/evidence/forge/p04/prime.json -Raw|ConvertFrom-Json
    Confirm-Condition ((Get-Identity $exe) -ceq $old.seed) 'reference identity'
    $head=(Get-Part forge/compiler main)+(Get-Part native/port)
    $emit=Get-Part suite/target main
    $verifier=$head+$emit+(Get-Part experiments/suite/origin)
    $sources=$head+(Get-Part native/make construct)+(Get-Part turn/stream main)+$emit+(Get-Part suite/build)
    $bytes=$utf8.GetBytes($sources)
    Confirm-Condition ($bytes.Length -ge 8 -and $bytes.Length -le 69000) 'body range'
    [IO.File]::WriteAllText("$out\emit.cclng",$verifier,$utf8)
    $words=[Collections.Generic.List[long]]::new()
    $words.Add(-$bytes.Length)
    for($i=0;$i -lt $bytes.Length;$i+=7){
        $chunk=[byte[]]::new(8)
        [Array]::Copy($bytes,$i,$chunk,0,[math]::Min(7,$bytes.Length-$i))
        $words.Add([BitConverter]::ToInt64($chunk))
    }
    [IO.File]::WriteAllText("$out\body.ints",($words -join "`n")+"`n",$utf8)
    Copy-Input $out $ev emit.cclng
    Copy-Input $out $ev body.ints
    $log.input=[ordered]@{body=Get-Digest $bytes;adapter=Get-Identity "$out\emit.cclng";packed=Get-Identity "$out\body.ints";words=$words.Count}
    $log.args=@('run','emit.cclng','--no-project','--locale','en','--input','body.ints','--steps',"$($limit.steps_per_run)",'--quota-bytes',"$($limit.live_bytes)",'--output-bytes',"$($limit.output_bytes)",'--json')
    $si=[Diagnostics.ProcessStartInfo]::new($exe)
    $si.WorkingDirectory=$out
    $si.UseShellExecute=$false
    $si.CreateNoWindow=$true
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardInput=$si.RedirectStandardOutput=$si.RedirectStandardError=$true
    foreach($v in $log.args){$si.ArgumentList.Add($v)}
    $clock=[Diagnostics.Stopwatch]::StartNew()
    $p=[Diagnostics.Process]::Start($si)
    $p.StandardInput.Close()
    $result=[IO.MemoryStream]::new()
    $task=$p.StandardOutput.BaseStream.CopyToAsync($result)
    $stderr=$p.StandardError.ReadToEndAsync()
    $timed=!$p.WaitForExit($limit.per_call_ms)
    if($timed){$p.Kill($true);$p.WaitForExit()}
    $task.GetAwaiter().GetResult()|Out-Null
    $raw=$result.ToArray()
    [IO.File]::WriteAllBytes("$ev\execution.json",$raw)
    $call=[ordered]@{exe=(Split-Path $exe -Leaf);image=$old.seed;exit=$p.ExitCode;timeout=$timed;wall_ms=$clock.ElapsedMilliseconds;cpu_ms=$p.TotalProcessorTime.TotalMilliseconds;stderr=$stderr.Result;stdout_sha=Get-Digest $raw;size=$raw.Length}
    $log.calls.reference=$call
    $p.Dispose()
    Confirm-Condition (!$timed -and !$call.exit -and !$call.stderr) 'reference execution'
    $trial=$utf8.GetString($raw)|ConvertFrom-Json
    Confirm-Condition (!$trial.fault -and !$trial.stats.live_bytes -and $trial.output.Count -le 131072) 'reference status'
    $rebuilt=[byte[]]$trial.output
    # Compare with the published bytes only now, without extracting executables.
    $base=Get-Content docs/evidence/suite/b02/result.json -Raw|ConvertFrom-Json
    $z=[IO.Compression.ZipFile]::OpenRead("$homeDir\docs\evidence\suite\b02\CCL-Suite-1.zip")
    try{
        $published=[IO.MemoryStream]::new()
        $s=$z.GetEntry('start.exe').Open()
        try{$s.CopyTo($published)}finally{$s.Dispose()}
        $start=$published.ToArray()
    }finally{$z.Dispose()}
    $log.generated=[ordered]@{size=$rebuilt.Length;sha=Get-Digest $rebuilt;steps=$trial.stats.steps;live_peak=$trial.stats.peak_bytes}
    Confirm-Condition ($log.input.body -ceq $base.calls.body.stdout_sha -and $log.generated.sha -ceq $base.products.'build.exe'.sha -and [Linq.Enumerable]::SequenceEqual[byte]($rebuilt,$start)) 'origin mismatch'
    $start[512]=$start[512] -bxor 1
    $bytes[11]=$bytes[11] -bxor 1
    $log.control=[ordered]@{image=Get-Digest $start;source=Get-Digest $bytes}
    Confirm-Condition (![Linq.Enumerable]::SequenceEqual[byte]($rebuilt,$start) -and ($log.control.source -cne $log.input.body)) 'negative controls'
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
