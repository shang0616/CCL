param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\continuity.ps1"
Open-Tally $Run
try{
    Use-Images
    $a=New-World a
    Call-Lab init live $a "1 $one`n6`n"
    $ticket=$log.calls.init.stdout.Split("`n")[1]+"`n"
    $b=New-World b
    foreach($file in 'ask/000','w/001'){Copy-Input $a $b $file}
    Set-Reading $a 1 $first
    Set-Reading $b 1 "$one 1 7 2 3 4 5 1"
    Call-Lab billA meter $a $ticket
    Call-Lab billB meter $b $ticket
    Call-Lab readA view $a "5`n"
    Call-Lab readB view $b "5`n"
    Save-Slots $a A
    Call-Lab crossed live $b (Command-Key $ticket 8)
    Save-Slots $b B
    Confirm-Condition (!(Test-Path "$b\end\000")) 'approval from A accepted on a different reading B'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
