# External observation and controlled process interruption. Does not decide the successor.
param([Parameter(Mandatory)][string]$Build,[Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$built=(Resolve-Path $Build).Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$kit="$dir\kit with spaces"
$bin="$kit\ready"
$manifest=Get-Content "$built\build.json" -Raw|ConvertFrom-Json -AsHashtable
$handoff=Get-Content "$root\docs\evidence\forge\h01\result.json" -Raw|ConvertFrom-Json -AsHashtable
$w=[Diagnostics.Stopwatch]::StartNew()
$log=[ordered]@{passed=$false;archive=(Get-FileHash "$built\CCL-Cell-win64.zip").Hash;
    calls=[ordered]@{};milestones=[ordered]@{};snapshots=[ordered]@{};environment=@('SystemRoot','PATH=');
    max_children=0;platform=[Environment]::OSVersion.VersionString}
$running=[Collections.Generic.List[object]]::new()

function Assert-Same([string]$what,$actual,$expected){
    if([string]$actual -cne [string]$expected){throw "$what got [$actual] expected [$expected]"}
}
function Convert-Frame([string]$s){return ($s.Trim() -replace '\s+', "`n")+"`n"}
function Get-Words([string]$s){return ($s.Trim() -replace '\s+', ' ')}
function Get-Seal([string[]]$rows){
    if(!$rows.Count){return '0'}
    $entries="420 1 $($rows.Count) "+($rows -join ' ')
    $values=$entries.Split(' ')
    Assert-Same 'record width' $values.Count (3+11*$rows.Count)
    $m=1000000007L
    $factor=1L
    $check=0L
    for($i=$values.Count-1;$i -ge 0;$i--){
        $check=($check+([long]$values[$i]+2L)*$factor)%$m
        $factor=($factor*257L)%$m
    }
    return "$($values.Count+1) $entries $check"
}
function Start-Action($name,$image,[string[]]$argv,$upper,[string]$data=''){
    if($w.Elapsed.TotalSeconds -gt 65 -or $log.max_children+$upper -gt 175){throw 'run limit'}
    if($log.calls.Contains($name)){throw "repeated label $name"}
    $log.max_children+=$upper
    $si=[Diagnostics.ProcessStartInfo]::new($image)
    $si.WorkingDirectory=$dir
    $si.UseShellExecute=$false
    $si.CreateNoWindow=$true
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardInput=$si.RedirectStandardOutput=$si.RedirectStandardError=$true
    foreach($arg in $argv){$si.ArgumentList.Add($arg)}
    $r=[ordered]@{start_ms=$w.ElapsedMilliseconds;args=$argv;image=(Get-FileHash $image).Hash;upper=$upper;data=$data}
    $log.calls[$name]=$r
    $p=[Diagnostics.Process]::Start($si)
    $job=@{process=$p;output=$p.StandardOutput.ReadToEndAsync();error=$p.StandardError.ReadToEndAsync();row=$r;name=$name}
    $running.Add($job)
    if($data){
        $bytes=[Text.Encoding]::ASCII.GetBytes((Convert-Frame $data))
        $p.StandardInput.BaseStream.Write($bytes,0,$bytes.Length)
        $p.StandardInput.Close()
    }
    return $job
}
function Complete-Action($job,[int]$want=0,[switch]$Interrupt){
    $p=$job.process
    if($Interrupt){
        if($p.HasExited){throw "not waiting $($job.name)"}
        $p.Kill($true)
        $job.row.forced_stop=$true
    }
    if(!$p.WaitForExit(5000)){$p.Kill($true);throw "timeout $($job.name)"}
    $r=$job.row
    $r.end_ms=$w.ElapsedMilliseconds
    $r.stdout=$job.output.Result
    $r.stderr=$job.error.Result
    $r.exit=$p.ExitCode
    $r.direct_cpu_ms=$p.TotalProcessorTime.TotalMilliseconds
    $p.Dispose()
    [void]$running.Remove($job)
    if($Interrupt){if(!$r.exit){throw 'unexpected exit at interruption'}}
    else{Assert-Same "$($job.name) exit" $r.exit $want}
    if($r.exit -and $r.stdout){throw "failed command returned data $($job.name)"}
    return Get-Words $r.stdout
}
function Start-Step([string]$name,[string]$verb,[string]$frame='',[string]$session='world',[string]$adapter='step'){
    $argv=@('/d','/a','/c','call',".\kit with spaces\ready\$adapter.cmd",$verb,$session)
    $upper=if($verb -eq 'status'){3}elseif($verb -eq 'init'){1}else{8}
    if($frame){
        [IO.File]::WriteAllText("$dir\$name.ints",(Convert-Frame $frame))
        $argv+="$name.ints"
    }
    $job=Start-Action $name "$env:SystemRoot\System32\cmd.exe" $argv $upper
    $job.row.frame=$frame
    return $job
}
function Test-Head([int]$n){
    $list=Get-ChildItem "$dir\world" -Directory -Filter 'v*'
    Assert-Same 'head count' $list.Count ($n+1)
    for($j=0;$j -le $n;$j++){
        $bytes=[IO.File]::ReadAllText("$dir\world\v$j\head.ints")
        Assert-Same "committed v$j" $bytes (Convert-Frame $answers[$j])
        $log.snapshots["v$j"]=$bytes
    }
}
function Test-Step($name,$verb,$frame,$expected,$n){
    $job=Start-Step $name $verb $frame
    $text=Complete-Action $job
    Assert-Same $name $text $expected
    Test-Head $n
}
function Wait-Barrier($job,$which){
    $until=$w.ElapsedMilliseconds+5000
    while(!(Test-Path "$dir\$which")){
        if($job.process.HasExited -or $w.ElapsedMilliseconds -gt $until){
            if($job.process.HasExited){[void](Complete-Action $job)}
            throw "no barrier $which"
        }
        Start-Sleep -Milliseconds 10
    }
    $log.milestones[$which]=$w.ElapsedMilliseconds
}
function New-Barriers($name){
    # Only instrumentation: block the adapter on redirected stdin around its one ren.
    $base=[IO.File]::ReadAllText("$bin\step.cmd")
    $rename='ren "pending-%job%" "v%next%" >nul || goto uncertain'
    if(!$base.Contains($rename)){throw 'marker missing'}
    $before="echo waiting> ..\$name-before`nset /p barrier=`n"
    $after="`necho waiting> ..\$name-after`nset /p barrier="
    $text=$base.Replace($rename,$before+$rename+$after)
    [IO.File]::WriteAllText("$bin\$name.cmd",$text)
    $log["adapter_$name"]=(Get-FileHash "$bin\$name.cmd").Hash
}
function New-Subset($session,[int[]]$keep){
    foreach($n in $keep){
        [void][IO.Directory]::CreateDirectory("$dir\$session\v$n")
        [IO.File]::Copy("$dir\world\v$n\head.ints","$dir\$session\v$n\head.ints")
    }
}
try{
    if(!$manifest.passed){throw 'invalid build'}
    Assert-Same 'archive' $log.archive $manifest.archive
    [IO.Compression.ZipFile]::ExtractToDirectory("$built\CCL-Cell-win64.zip",$kit)
    $files=Get-ChildItem -File -Recurse $kit
    Assert-Same 'member count' $files.Count $manifest.files.Count
    foreach($f in $files){
        $key=[IO.Path]::GetRelativePath($kit,$f.FullName).Replace('\','/')
        Assert-Same $key (Get-FileHash $f.FullName).Hash $manifest.files[$key]
    }
    $r0='1 9 1 1 4 1 2 3 4 5 17'
    $r1='2 9 1 1 0 1 2 3 4 5 17'
    $r2='2 9 1 2 0 1 2 3 4 5 17'
    $r3='3 9 1 1 0 0 0 0 0 0 0'
    $h1=Get-Seal @($r0)
    $h2=Get-Seal @($r0,$r1)
    $h3=Get-Seal @($r0,$r1,$r2)
    $h4=Get-Seal @($r0,$r1,$r2,$r3)
    $answers=@('0 0',"1 1 1 9 1 7 1 7 0 -1 0 $h1","1 2 1 9 1 7 1 7 2 17 1 $h2",
               "1 3 1 9 1 7 1 7 2 17 3 $h3","1 4 1 9 1 7 1 7 2 17 2 $h4")
    $fixtures=@('open','before-write','corroborate','withdraw')
    for($i=1;$i -le 4;$i++){
        Assert-Same "oracle $i" $answers[$i] (Get-Words $handoff.calls[$fixtures[$i-1]].stdout)
    }
    $lost='-1 -1 -1 -1 -1 -1 -1 -1'
    $open=Get-Words ([IO.File]::ReadAllText("$kit\forge\demo\open.ints"))
    $packet=Get-Words ([IO.File]::ReadAllText("$kit\forge\demo\late.ints"))
    $right="0 $h1 $packet"
    $alt="0 $h1 11 1 2 9 1 1 1 2 3 4 5 7"
    [void](Complete-Action (Start-Step init init))
    [void](Complete-Action (Start-Step existing init) 2)
    Test-Step initial status '' '0 0' 0
    Test-Step open view $open $answers[1] 1
    Test-Step denied view $right "1 1 4 $lost $h1" 1
    New-Barriers stop
    New-Barriers win
    New-Barriers race
    $stop=Start-Step interrupted observe $right world stop
    Wait-Barrier $stop stop-before
    [void](Complete-Action $stop -Interrupt)
    Test-Step after-stop status '' "0 $h1" 1

    $win=Start-Step writer-a observe $right world win
    $race=Start-Step writer-b observe $alt world race
    Wait-Barrier $win win-before
    Wait-Barrier $race race-before
    Test-Head 1
    $win.process.StandardInput.WriteLine('go')
    $win.process.StandardInput.Flush()
    Wait-Barrier $win win-after
    $race.process.StandardInput.WriteLine('go')
    $race.process.StandardInput.Flush()
    [void](Complete-Action $race 3)
    [void](Complete-Action $win -Interrupt)
    Test-Step after-rename status '' "0 $h2" 2
    Test-Step repeat observe $right "1 2 9 $lost $h2" 2
    Test-Step stale observe $alt "1 2 3 $lost $h2" 2
    $other=Get-Words $handoff.calls['other-branch'].stdout
    $extra='11 2 2 9 1 2 1 2 3 4 5 17'
    Test-Step fork observe "$other $extra" "1 2 3 $lost $h2" 2
    Test-Step second-root observe "$($answers[2]) $extra" $answers[3] 3
    Test-Step withdraw observe "$($answers[3]) 5 3 3 9 1 1" $answers[4] 4
    Test-Step no-resurrection observe $right "1 4 3 $lost $h4" 4
    Test-Step read view "0 $h4 4 4 0 9 1" "1 4 0 9 1 7 1 7 2 17 2 $h4" 4
    Test-Step final status '' "0 $h4" 4
    [void](Complete-Action (Start-Step trailing observe "$right $packet") 2)
    Test-Head 4
    # Directly pass well-formed but inadmissible proposals to the second CCL check.
    $valid="1 $($answers[2]) 0 $h1"
    foreach($case in @(@('no-authority','view',"$valid $right"),
                       @('wrong-request','observe',"$valid $alt"),
                       @('bad-prefix','observe',"2 $($answers[3]) 0 $h2 $other $extra"))){
        $label,$kind,$data=$case
        [void](Complete-Action (Start-Action $label "$bin\gate-$kind.exe" @() 1 $data) 2)
    }
    New-Subset gap @(0,1,3,4)
    New-Subset damage @(0,1,2)
    New-Subset suffix @(0,1)
    New-Subset wrongslot @(0,1,2)
    [IO.File]::WriteAllText("$dir\damage\v2\head.ints",(Convert-Frame ($answers[2] -replace ' \d+$',' 0')))
    [IO.File]::WriteAllText("$dir\wrongslot\v2\head.ints",(Convert-Frame $answers[1]))
    foreach($case in 'gap','damage','wrongslot'){
        [void](Complete-Action (Start-Step $case status '' $case) 2)
    }
    $prefix=Complete-Action (Start-Step suffix status '' suffix)
    Assert-Same 'rollback blind spot' $prefix "0 $h1"
    $log.rollback_detected=$false
    Test-Head 4
    $log.passed=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{
    foreach($j in $running){
        if(!$j.process.HasExited){$j.process.Kill($true);$j.process.WaitForExit()}
        $j.process.Dispose()
    }
    $log.scratch_bytes=(Get-ChildItem -File -Recurse $dir|Measure-Object Length -Sum).Sum
    $log.wall_ms=$w.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 12|Set-Content "$dir\result.json" -Encoding utf8NoBOM
    Write-Output "passed=$($log.passed) calls=$($log.calls.Count) upper=$($log.max_children) wall_ms=$($log.wall_ms)"
}
