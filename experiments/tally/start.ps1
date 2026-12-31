param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Tally $Run
try{
    Build-Lab
    $r=New-World first
    Set-Reading $r 1 $first
    Call-Lab init live $r $start
    Call-Lab ask live $r "6`n"
    $wire=$log.calls.ask.stdout
    $approve=Command-Key $wire 8
    $commit=Command-Key $wire 9
    Call-Lab pending view $r "5`n0 9 1`n"
    Call-Lab paid meter $r $wire 0 "71 1 1 2 3 4 5 17`n"
    Call-Lab before live $r "5`n0 9 1`n"
    Call-Lab approve live $r $approve
    Call-Lab commit live $r ($commit+"5`n0 9 1`n")
    Confirm-Condition ($log.states.commit['w/003'] -ceq $base.slots['003']) 'legacy'
    Save-Slots $r raw
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
