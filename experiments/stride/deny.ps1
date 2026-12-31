param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
Open-Stride $Run
try{
    Use-Stride $Build
    $no=New-Trial no "641 41 7 8 $one 2 3`n"
    Invoke-Relay refuse $no '641 3 0 0 8 1 9 1 1'
    $d=New-Trial denied "641 41 7 8 $one 3 2`n"
    Invoke-Relay denied $d '641 5 2 1 7 1 9 1 1'
    Call-Lab stillDenied agent $d "1`n" 0 "641 5 2 1 7 1 9 1 1`n"
    Call-Lab forged agent $d "8 1 1 2 3 4 5 17`n" 2 ''
    Check-Set $log.states.denied $log.states.forged 'no write'
    $a=New-Trial capped "641 41 7 1 $one 3 3`n"
    Invoke-Relay capped $a '641 2 4 1 0 2 9 1 2'
    $p=New-Trial partial "641 41 7 8 $one 1 3`n"
    Invoke-Relay partial $p '641 3 4 1 7 2 9 1 2'
    $b=New-Trial silent $scope @($other,$second)
    Invoke-Relay silent $b '641 7 1 1 7 2 9 1 1'
    Call-Lab noRetry agent $b "1`n" 0 "641 4 1 1 7 2 9 1 1`n"
    Check-Set $log.states.silent $log.states.noRetry 'no second request'
    $c=New-Trial ambiguous $scope @($first,"$one 1 1 2 3 4 5 12",$other,$second)
    Invoke-Relay ambiguous $c '641 7 1 1 7 2 9 1 1'
    $u=New-Trial bad "641 41 7 8 $one 3 3 $one 3 3`n"
    Remember-World fresh $u
    Call-Lab invalid agent $u "1`n" 2 ''
    Check-Set $log.states.fresh $log.states.invalid 'reject invalid before opening'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
