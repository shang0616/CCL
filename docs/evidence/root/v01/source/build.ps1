param([Parameter(Mandatory)][string]$Run,[string]$Reference='target\seed\ccl.exe')
. "$PSScriptRoot\common.ps1"
function Get-Unit([string]$name,[string]$from='',[string]$before=''){
    $b=[IO.File]::ReadAllBytes("$homeDir\$name.cclng")
    $s=$utf8.GetString($b)
    Confirm-Condition ($s.Length -eq $b.Length -and $s.EndsWith("`n")) "ASCII module $name"
    if($before){$s=$s.Substring(0,$s.IndexOf("`nfn $before(")+1)}
    if($from){$s=$s.Substring($s.IndexOf("`nfn $from(")+1)}
    Confirm-Condition ($s.Length -gt 1) 'splice'
    return $s
}
Open-Root $Run 4
try{
    $front=(Get-Unit forge/compiler '' finish)+(Get-Unit forge/compiler output main)+(Get-Unit native/port '' assemble)
    $emit=Get-Unit root/emit
    $body=$utf8.GetBytes($front+(Get-Unit native/make '' compose)+$emit+(Get-Unit root/base))
    $driver=$utf8.GetBytes($front+$emit+(Get-Unit experiments/suite/origin).Replace('kitimage(a,n,mut w)','stem(a,n,mut w,false)'))
    $bridge=$utf8.GetBytes($front+$emit+(Get-Unit suite/prime).Replace('kitimage(a,n,mut w)','stem(a,n,mut w,false)'))
    $log.body=Get-Digest $body
    Confirm-Condition ($body.Length -le 69000 -and $bridge.Length -le 69000) 'size'
    $exe=(Resolve-Path -LiteralPath $Reference).Path
    $parent=Get-Content docs/evidence/forge/p04/prime.json -Raw|ConvertFrom-Json
    Confirm-Condition ((Get-Identity $exe) -ceq $parent.seed) 'prior executable'
    $transport=[Collections.Generic.List[long]]::new()
    $transport.Add(-$body.Length)
    for($i=0;$i -lt $body.Length;$i+=7){
        $word=0L
        for($j=[Math]::Min($i+7,$body.Length)-1;$j -ge $i;$j--){$word=$word*256+$body[$j]}
        $transport.Add($word)
    }
    [IO.File]::WriteAllText("$out\source.ints",($transport -join "`n")+"`n",$utf8)
    [IO.File]::WriteAllBytes("$out\emit.cclng",$driver)
    Copy-Input $out $ev source.ints
    Copy-Input $out $ev emit.cclng
    $log.args=@('run','emit.cclng','--no-project','--locale','en','--input','source.ints','--steps','40000000','--quota-bytes','16000000','--output-bytes','4194304','--json')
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
    $stream=[IO.File]::OpenWrite("$ev\execution.json")
    $task=$p.StandardOutput.BaseStream.CopyToAsync($stream)
    $errorTask=$p.StandardError.ReadToEndAsync()
    $timed=!$p.WaitForExit(15000)
    if($timed){$p.Kill($true);$p.WaitForExit()}
    $task.GetAwaiter().GetResult()|Out-Null
    $stream.Dispose()
    $log.calls.s0=[ordered]@{exe='ccl.exe';image=$parent.seed;exit=$p.ExitCode;timeout=$timed;wall_ms=$clock.ElapsedMilliseconds;cpu_ms=$p.TotalProcessorTime.TotalMilliseconds;stderr=$errorTask.Result;stdout_sha=Get-Identity "$ev\execution.json"}
    $p.Dispose()
    Confirm-Condition (!$timed -and !$log.calls.s0.exit -and !$log.calls.s0.stderr) 'reference execution'
    $trial=Get-Content -LiteralPath "$ev\execution.json" -Raw|ConvertFrom-Json
    Confirm-Condition (!$trial.fault -and !$trial.stats.live_bytes) 'reference status'
    $oracle=[byte[]]$trial.output
    # The second path uses only the earlier Forge program from its original receipt.
    $old=[byte[]](Get-Content docs/evidence/forge/p04/execution.json -Raw|ConvertFrom-Json).output
    Confirm-Condition ((Get-Digest $old) -ceq $parent.image) 'Forge'
    [IO.File]::WriteAllBytes("$out\forge.exe",$old)
    $mid=Invoke-Native "$out\forge.exe" $out bridge $bridge binary
    [IO.File]::WriteAllBytes("$out\emit.exe",$mid)
    $log.mid=Test-Image "$out\emit.exe" $false
    $seed=Invoke-Native "$out\emit.exe" $out base $body binary
    Confirm-Condition ([Linq.Enumerable]::SequenceEqual[byte]($oracle,$seed)) 'disagree'
    Confirm-Condition ($seed.Length*5 -le 4*$baseline.products.'build.exe'.size) 'size gate'
    $dir="$out\source"
    # Only copy the non-executable inventory, never extract the Suite seed.
    $alias=@{'使用说明.txt'='suite\使用说明.txt';'Direct.txt'='native\使用说明.txt';'w/000'='cell\zero.ints';'p/000'='suite\zero'}
    foreach($name in $baseline.sources.Keys){
        if($name -eq 'start.exe'){continue}
        $from=$alias[$name] ?? $name
        Copy-Input $homeDir $dir $from $name
        Confirm-Condition ((Get-Identity "$dir\$name") -ceq $baseline.sources[$name]) $name
    }
    foreach($name in 'emit','lift','base'){Copy-Input $homeDir $dir "root\$name.cclng"}
    Copy-Input $homeDir $dir 'root\使用说明.txt' '从这里开始.txt'
    [IO.File]::WriteAllBytes("$dir\base.exe",$seed)
    $log.initial=Read-Slots "$dir\base.exe" $false
    $log.sources=Get-Inventory $dir
    $zip="$ev\CCL-Root-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.archive=Get-Identity $zip
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
