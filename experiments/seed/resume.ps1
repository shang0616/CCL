# Replay only copies of earlier public checkpoints. A previous binary is not needed.
param([Parameter(Mandatory)][string]$Bin,[Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$parent='docs/evidence/live/proof01.json'
$old=Get-Content "$root/$parent" -Encoding utf8 -Raw|ConvertFrom-Json
$exe=(Resolve-Path "$Bin/chuzhi.exe").Path
$log=[ordered]@{prior=$parent;digest=(Get-FileHash $exe).Hash;calls=@();passed=$false}
function Resume-Checkpoint($name,$checkpoint,$flags,$lines,$expected,$change=$false) {
    $file="$dir\$name"
    [IO.File]::WriteAllText($file,$checkpoint)
    $si=[Diagnostics.ProcessStartInfo]::new($exe)
    $si.WorkingDirectory=$dir
    $si.CreateNoWindow=$true
    $si.UseShellExecute=$false
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardInput=$si.RedirectStandardOutput=$si.RedirectStandardError=$true
    $si.StandardInputEncoding=$si.StandardOutputEncoding=$si.StandardErrorEncoding=[Text.UTF8Encoding]::new($false)
    foreach($a in (@('--state',$name)+$flags)){$si.ArgumentList.Add($a)}
    $clock=[Diagnostics.Stopwatch]::StartNew()
    $p=[Diagnostics.Process]::Start($si)
    $o=$p.StandardOutput.ReadToEndAsync()
    $e=$p.StandardError.ReadToEndAsync()
    $p.StandardInput.Write($lines)
    $p.StandardInput.Close()
    if(!$p.WaitForExit(8000)){$p.Kill($true);$p.WaitForExit()}
    $final=[IO.File]::ReadAllText($file)
    $log.calls+=@{state=$name;before=$checkpoint;after=$final;flags=$flags;stdin=$lines;out=$o.Result;err=$e.Result;
        code=$p.ExitCode;wall_ms=$clock.ElapsedMilliseconds;cpu_ms=$p.TotalProcessorTime.TotalMilliseconds}
    $p.Dispose()
    if($log.calls[-1].code -or !$o.Result.Contains($expected) -or ($change -ne ($checkpoint -cne $final))){throw "mismatch $name"}
    if($name -eq 'queue.ints' -and $final.Trim() -cne $expected){throw 'queue divergence'}
}
try{
    Resume-Checkpoint 'history.json' $old.final @('--live') '7 0 9 1' '7 0 9 1 7 1 7 2 17 1'
    Resume-Checkpoint 'update.json' $old.start @('--live','--observe') '1 2 9 1 1 1 2 3 4 5 17' '2 1 9 1 7 1 7 2 17 1' $true
    Resume-Checkpoint 'profile.json' $old.conventions @() "原文 柳XXXX`n把青羽 X 改为 Y" '预览  柳YXXX'
    $data="$root/docs/evidence/relay/direct-01"
    Resume-Checkpoint 'queue.ints' ([IO.File]::ReadAllText("$data/1.ints")) @('--relay','-') '' ([IO.File]::ReadAllText("$data/2.ints").Replace("`r","").Trim()) $true
    $log.passed=$true
}finally{
    $log|ConvertTo-Json -Depth 8|Set-Content "$dir\result.json" -Encoding utf8NoBOM
    Write-Output "calls=$($log.calls.Count) passed=$($log.passed)"
}
