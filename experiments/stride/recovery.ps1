param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
function Fork-Trial($source,$name){
    $dest="$out\$name"
    foreach($kind in 'w','ask','bill','end','sample'){New-Folder "$dest\$kind"}
    foreach($file in (Get-Inventory $source).Keys){Copy-Input $source $dest $file}
    return $dest
}
function Test-Closed($name,$dir,$exitCode=2){
    Remember-World "before-$name" $dir
    Call-Lab $name agent $dir "1`n" $exitCode ''
    Check-Set $log.states["before-$name"] $log.states[$name] $name
    Save-Slots $dir "reject-$name"
}
Open-Stride $Run
try{
    Use-Stride $Build
    $a=New-Trial first
    Check-Limit
    $job=New-Native "$out\agent\linked.exe" $a
    $data=$utf8.GetBytes("1`n")
    try{
        Send-Bytes $job $data
        while(!$job.p.HasExited -and $job.timer.ElapsedMilliseconds -lt 2000){
            if($utf8.GetString($job.data.ToArray()).Contains("`n-1 1 1 ")){break}
            [Threading.Thread]::Sleep(1)
        }
        $alive=!$job.p.HasExited
    }finally{
        if(!$job.p.HasExited){$job.p.Kill()}
        [void](Complete-Call $job stopped $data)
        $log.calls.stopped.alive=$alive
        Save-Slots $a interrupted
        Remember-World stopped $a
    }
    Confirm-Condition ($alive -and $log.calls.stopped.exit -ne 0) 'killed in flight'
    $wake=$log.calls.stopped.stdout.TrimEnd().Split("`n")[-1]+"`n"
    Call-Lab refused agent $a "1`n" 0 "641 4 1 1 7 2 9 1 1`n"
    Check-Set $log.states.stopped $log.states.refused 'no retry'
    $t=Fork-Trial $a twin
    [IO.File]::WriteAllText("$t\sample\000","$one 1 1 2 3 4 5 12`n")
    $k=Fork-Trial $a stopMeter
    [IO.File]::WriteAllText("$k\halt","1`n")
    Call-Lab haltMeter meter $k $wake 0 "641 6 1 1 7 2 9 1 1`n"
    $wrong=New-Trial shifted
    Call-Lab newTicket agent $wrong "2`n"
    Call-Lab stale meter $wrong $wake 2 ''
    Check-Set $log.states.newTicket $log.states.stale 'old wake'
    Call-Lab delivered meter $a $wake
    $ack=$log.calls.delivered.stdout
    Save-Slots $a paid
    Call-Lab duplicate meter $a $wake 0 $ack
    Check-Set $log.states.delivered $log.states.duplicate 'no double debit'
    Call-Lab billed agent $a "0`n" 0 "641 0 2 1 7 2 9 1 1`n"
    $auto=Fork-Trial $a auto
    Invoke-Relay recovered $auto '641 1 4 3 5 5 9 1 2'
    Confirm-First $auto
    $j=Fork-Trial $a stopJudge
    [IO.File]::WriteAllText("$j\halt","1`n")
    Call-Lab haltJudge judge $j $ack 0 "641 6 2 1 7 2 9 1 1`n"
    $bad=Fork-Trial $a changed
    [IO.File]::WriteAllText("$bad\sample\000","$one 1 1 2 3 4 5 12`n")
    Remember-World beforeChanged $bad
    Call-Lab rechecked judge $bad $ack 2 ''
    Check-Set $log.states.beforeChanged $log.states.rechecked 'judge rechecks the sample'
    Call-Lab approval judge $a $ack 0 "643 1`n"
    Call-Lab ready agent $a "0`n" 0 "641 0 3 1 7 2 9 1 1`n"
    Save-Slots $a approved
    Call-Lab otherBill meter $t $wake
    Copy-Input $a $t end/000
    Test-Closed swapped $t
    foreach($item in @(
        @('branch',$scope.Replace('41 7','42 7')),
        @('revision',$scope.Replace('41 7','41 8')),
        @('cost',$scope.Replace('7 8','7 7')),
        @('scope',$scope.Replace('17 3 3','17 3 0')),
        @('task',$scope.Replace('5 17','5 16')))){
        $r=Fork-Trial $a $item[0]
        [IO.File]::WriteAllText("$r\permit",$item[1])
        Test-Closed $item[0] $r
    }
    $s=Fork-Trial $a paused
    [IO.File]::WriteAllText("$s\halt","1`n")
    Call-Lab paused agent $s "1`n" 0 "641 6 3 1 7 2 9 1 1`n"
    $broken=Fork-Trial $a short
    [IO.File]::WriteAllBytes("$broken\end\000",[byte[]]@())
    # Zero bytes is rejected by the native slot reader before application checks.
    Test-Closed empty $broken 9
    $copy=Fork-Trial $a old
    Invoke-Relay continued $a '641 1 4 3 5 5 9 1 2'
    Confirm-First $a
    Call-Lab rollback agent $copy "0`n" 0 $log.calls.ready.stdout
    Check-Set $log.states.ready $log.states.rollback 'old complete snapshot indistinguishable'
    Call-Lab repeat agent $a "1`n" 0 "641 1 4 3 5 5 9 1 2`n"
    Check-Set $log.states.continued $log.states.repeat 'no new effects'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
