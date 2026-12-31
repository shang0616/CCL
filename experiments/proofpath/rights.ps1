param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
Open-ProofPath $Run
try{
    Use-ProofPath $Build
    $d="$out\policy"
    New-View $d
    Epoch $d 0 1 0
    Epoch $d 1 1 0 'invalid' '0 1 1 1'
    Epoch $d 2 1 0 'invalid' '1 0 1 1'
    Epoch $d 3 1 0 $g '1 1 0 1'
    Epoch $d 4 0 1 'invalid' '0 1 1 1'
    Epoch $d 5 0 1 'invalid' '1 1 1 0'
    Epoch $d 6 1 1 $g '1 1 1 0'
    Epoch $d 7 1 0 $null
    Epoch $d 8 0 0 "$g 0 5 1 7"
    Epoch $d 9 0 0 'invalid' '0 1 1 1'
    Epoch $d 10 1 0 "$g 0 5 1 7"
    Epoch $d 11 1 0 $g '1 1 1 1' 1 '5 0'
    $wire=(Request-Lines 3 8)+"8 4`n9 4`n10 3`n11 3`n"
    Run-Series rights $d $wire
    $codes=$log.calls.'rights-judge'.stdout.TrimEnd().Split("`n")|ForEach-Object {$_.Split(' ')[3]}
    Confirm-Condition (($codes -join ',') -ceq '0,3,1,6,0,2,0,4,5,3,0,0') 'rights'
    Run-Series replay $d $wire
    Check-Set $log.states.'rights-judge' $log.states.'replay-judge' 'idempotent'
    $a="$out\noCache"
    New-View $a
    Epoch $a 1 1 0
    Run-Series noCache $a "1 3`n"
    Confirm-Condition ($log.calls.'noCache-judge'.stdout.StartsWith('662 1 3 0 1 5 3 9 1 ')) 'cache optional for live'
    Epoch $a 0 1 0
    Run-Series later $a "0 3`n1 3`n"
    Confirm-Condition ($log.calls.'later-judge'.stdout.EndsWith($log.calls.'noCache-judge'.stdout)) 'no future hint'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
