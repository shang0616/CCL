param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
function Test-Reject($tag,$dir,$role='agent',$request="1`n"){
    Remember-World "before-$tag" $dir
    try{Call-Lab $tag $role $dir $request 2 ''}finally{Save-Slots $dir $tag}
    Check-Set $log.states["before-$tag"] $log.states[$tag] "reject $tag"
}
Open-Weave $Run
try{
    Use-Weave $Build
    $a=New-Trial cut
    Check-Limit
    $job=New-Native "$out\agent\linked.exe" $a
    $data=$utf8.GetBytes("1`n")
    try{
        Send-Bytes $job $data
        while(!$job.p.HasExited -and $job.timer.ElapsedMilliseconds -lt 2000){
            if($utf8.GetString($job.data.ToArray()).EndsWith("`n")){break}
            [Threading.Thread]::Sleep(1)
        }
        $alive=!$job.p.HasExited
    }finally{
        if(!$job.p.HasExited){$job.p.Kill()}
        [void](Complete-Call $job stopped $data)
        $log.calls.stopped.alive=$alive
        Save-Slots $a cut
    }
    Confirm-Condition ($alive -and $log.calls.stopped.exit -ne 0) 'interrupted while waiting'
    $wake=$log.calls.stopped.stdout
    Invoke-Relay bypass $a '653 1 5 1 4 0 1 1'
    Call-Lab delivered meter $a $wake 0 "654 1 1`n"
    Call-Lab duplicate meter $a $wake 0 "654 1 1`n"
    Save-Slots $a billed
    Check-Set $log.states.delivered $log.states.duplicate 'charge once'
    $wrong=Fork-Trial $a changed
    Copy-Input $wrong $wrong bill/001 open/000
    Test-Reject wrongGrant $wrong
    $rev=Fork-Trial $a version
    [IO.File]::WriteAllText("$rev\permit",$scope.Replace('41 7','41 8'))
    Test-Reject version $rev
    $deny=Fork-Trial $a blocked
    [IO.File]::WriteAllText("$deny\halt","1`n")
    Copy-Input $deny $deny bill/000 open/000
    Remember-World halt $deny
    Call-Lab haltAgent agent $deny "1`n"
    Check-Set $log.states.halt $log.states.haltAgent 'halted'
    Test-Reject haltMeter $deny meter $wake
    Copy-Input $a $a bill/000 open/000
    Invoke-Relay late $a '653 1 6 0 6 0 0 0'
    $c=New-Trial other $scope ($sensors -replace '^1 10 3$','1 10 0' -replace '^4 43 2$','4 40 2')
    Invoke-Relay other $c '653 1 5 1 4 0 1 1'
    $m=Fork-Trial $c before
    Copy-Input $c $c bill/000 open/000
    Invoke-Relay otherLate $c '653 1 6 0 6 0 0 0'
    # Before the late release, the old witness for task 3 was task 2.
    # Retain a valid new local task but graft the entire old dependent chain.
    $g=Fork-Trial $c graft
    foreach($part in 'ask','bill','end','done'){
        [IO.File]::Copy("$a\$part\002","$g\$part\002",$true)
    }
    Test-Reject graft $g
    $x=Fork-Trial $m approval
    Copy-Input $a $x open/000 open/000
    Test-Reject otherApproval $x
    $bad=New-Trial invalid ($scope.Replace('30 1 2','30 1 3'))
    Test-Reject cycle $bad
    $silent=New-Trial silent $scope ($sensors[0,1,2,3,5,6,7])
    Invoke-Relay missed $silent '653 3 1 5 0 0 1 5'
    Invoke-Relay resumed $silent '653 1 5 1 4 0 1 1'
    $denied=New-Trial denied ($scope.Replace('10 0 0 2','10 0 0 0'))
    Invoke-Relay absent $denied '653 1 4 2 4 0 0 2'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
