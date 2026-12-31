param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
. "$PSScriptRoot\loss.ps1"
Open-Weave $Run
try{
    Use-Weave $Build
    $auto=$scope.Replace('10 0 0 2','10 0 0 1')
    $a=New-Trial regular $auto
    Invoke-Relay clean $a '653 1 6 0 6 0 0 0'
    $u=Fork-Trial $a local
    Add-Loss $u '000' 1 -1
    Check-Replay local $u '653 1 6 0 4 2 0 0'
    $c=Fork-Trial $a conflict
    Add-Loss $c '001' 2 1
    Check-Replay conflict $c '653 1 6 0 3 3 0 0'
    $full=New-Trial double $auto ($sensors -replace '^2 20 0$','2 20 1')
    Invoke-Relay twoParents $full '653 1 6 0 6 0 0 0'
    Add-Loss $full '000' 1 -1
    Check-Replay shared $full '653 1 6 0 2 4 0 0'
    # Both witnesses could give a zero. Withdraw the one selected at issue.
    $alt=New-Trial alternative $auto ($sensors -replace '^1 10 3$','1 10 0' -replace '^4 43 2$','4 40 2')
    Invoke-Relay zeros $alt '653 1 6 0 6 0 0 0'
    Add-Loss $alt '000' 1 -1
    Check-Replay sameValue $alt '653 1 6 0 2 4 0 0'
    # Task 3 is now held. Stage a real approval without letting the agent
    # commit it, then withdraw the premise before resuming in a separate fork.
    $held=New-Trial held ($auto.Replace('30 1 2 1','30 1 2 2'))
    Invoke-Relay waiting $held '653 1 5 1 4 0 1 1'
    Copy-Input $held $held bill/002 open/002
    Call-Lab trigger agent $held "4`n"
    $wake=$log.calls.trigger.stdout.Split("`n")[0]+"`n"
    Call-Lab reviewOnly meter $held $wake 0 $wake
    Call-Lab lateApproval judge $held $wake 0 "655 3 3`n"
    Save-Slots $held uncommitted
    $bad=Fork-Trial $held late
    Add-Loss $bad '001' 1 -1
    Check-Replay late $bad '653 1 5 1 3 2 0 1'
    $ok=Fork-Trial $held unaffected
    Add-Loss $ok '000' 1 -1
    Invoke-Relay unaffected $ok '653 1 6 0 4 2 0 0'
    Invoke-Relay ordinary $held '653 1 6 0 6 0 0 0'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
