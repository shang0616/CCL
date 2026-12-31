param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
. "$PSScriptRoot\loss.ps1"
Open-Weave $Run
try{
    Use-Weave $Build
    # Exactly the same permit and eventual readings. Only the earlier
    # order of release changes. Both zero factors are independently sufficient.
    $zeros=$sensors -replace '^1 10 3$','1 10 0' -replace '^4 43 2$','4 40 2'
    foreach($name in 'early','later'){
        $a=New-Trial $name $scope $zeros
        $mode=if($name -eq 'early'){2}else{1}
        $wait=if($name -eq 'early'){'653 2 1 5 0 0 1 5'}else{'653 1 5 1 4 0 1 1'}
        Invoke-Relay "$name-wait" $a $wait $mode
        Copy-Input $a $a bill/000 open/000
        Invoke-Relay "$name-complete" $a '653 1 6 0 6 0 0 0'
        Add-Loss $a '000' 1 -1
        $result=if($name -eq 'early'){'653 1 6 0 2 4 0 0'}else{'653 1 6 0 4 2 0 0'}
        Check-Replay "$name-loss" $a $result
    }
    # Different source order and shape. Two separate outstanding requests,
    # unlock one only. No work on the second's dependent without its release.
    $test="651 89 23 6 107 0 0 2 103 0 0 2 111 0 0 1 45 3 1 1 66 2 0 1 1 4 5 1`n"
    $data=@("3 111 0","1 107 2","2 103 4","6 1 9","5 70 7","4 45 0")
    $b=New-Trial fork $test $data
    Invoke-Relay fork $b '653 1 5 1 3 0 2 1'
    Copy-Input $b $b bill/001 open/001
    Invoke-Relay second $b '653 1 6 0 5 0 1 0'
    Add-Loss $b '002' 2 7
    # v05 undercounted task 3 itself. Its two downstream users also lose support.
    Check-Replay counter $b '653 1 6 0 2 3 1 0'
    Copy-Input $b $b bill/000 open/000
    Invoke-Relay first $b '653 1 6 0 3 3 0 0'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
