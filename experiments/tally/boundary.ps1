param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
function New-PackedRow([long[]]$values){
    $check=[long]0
    foreach($v in $values){$check=[long](($check*257+$v+2)%1000000007)}
    $payload=[byte[]](($values+@($check))|ForEach-Object{[BitConverter]::GetBytes([uint32]($_+1))})
    return ,$payload
}
Open-Tally $Run
try{
    $cold=Get-Content "$repo\v06\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($kind in 'live','meter'){
        Copy-Input "$homeDir\target\tally\v06\cold\$kind" "$out\$kind" linked.exe
        $log.images[$kind]=$cold.images[$kind]
    }
    $seed="$homeDir\target\tally\v06\cold"
    $dir=New-World boundary
    [IO.File]::WriteAllBytes("$dir\w\001",[Convert]::FromHexString($cold.complete['w/001']))
    $log.fixture='synthetic seven cancellations, one valid opening from v06. No prior lab migrated.'
    for($q=1;$q -le 7;$q++){
        $words=@(632,$q,1,$q,2,3,4,5,6,7,8,9,1,1,1,9,1,1,4,1,2,3,4,5,17)
        $record=New-PackedRow $words
        $stamp=[BitConverter]::ToUInt32($record,100)-1
        $closed=New-PackedRow ($words+@($stamp,7))
        [IO.File]::WriteAllBytes(("$dir\ask\{0:d3}" -f ($q-1)),$record)
        [IO.File]::WriteAllBytes(("$dir\end\{0:d3}" -f ($q-1)),$closed)
    }
    Set-Reading $dir 8 $first
    Call-Lab eighth live $dir "6`n"
    $wire=$log.calls.eighth.stdout
    Confirm-Condition ($wire.StartsWith('61 8 1 ')) 'last credit'
    Call-Lab cancel live $dir ((Command-Key $wire 7)+"6`n")
    Confirm-Condition ($log.calls.cancel.stdout.StartsWith('62 5 8 0 1 ') -and $log.calls.cancel.stdout.EndsWith("1 8`n")) 'cancelled debit'
    Call-Lab late meter $dir $wire 2 ''
    Call-Lab restart live $dir "5`n6`n" 0 $log.calls.cancel.stdout
    Check-Set $log.states.cancel $log.states.restart 'no refund or late effect'
    Save-Slots $dir retired
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
