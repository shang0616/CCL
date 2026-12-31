param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\continuity.ps1"
Open-Tally $Run
try{
    Use-Images
    Write-ArchivePrograms
    $a=New-World issue
    Call-Lab init live $a $start
    Break-Owner $a interrupted "6`n" '^61 1 2 (\d+ ){8}9 1 1\n$'
    $wire=$log.calls.interrupted.stdout
    $yes=Command-Key $wire 8
    $finish=Command-Key $wire 9
    Call-Lab pending view $a "5`n"
    Affirm-Status pending 1 1 2
    Call-Lab save save $a "1`n"
    $b="$out\delivered"
    Copy-FromAnchor $a $b
    Call-Lab restore restore $b "2`n" 0 $log.calls.save.stdout
    Call-Lab identical save $b "0`n" 0 $log.calls.save.stdout
    Call-Lab replay view $b "5`n" 0 $log.calls.pending.stdout
    Check-Set $log.states.identical $log.states.save 'restored pending'
    Call-Lab absent meter $a "60 1`n" 0 "70 1`n"
    Call-Lab noRetry live $a ("6`n"+$yes+$finish+"0 9 1`n") 0 ("2 6`n"*3+"2 0 9 1 0 0 7 1 7 0 -1 0`n")
    Check-Set $log.states.noRetry $log.states.save 'no autonomous retry'
    Set-Reading $b 1 $first
    Lose-Ack $b $wire
    Call-Lab recognized view $b "5`n0 9 1`n"
    Affirm-Status recognized 2 1 2
    Call-Lab lookup meter $b "60 1`n" 0 "72 1 1 2 3 4 5 17`n"
    Call-Lab resend meter $b $wire 0 $log.calls.lookup.stdout
    Check-Set $log.states.lost $log.states.resend 'dedup'
    Call-Lab altered save $b "0`n" 2 ''
    Call-Lab tooSoon live $b $finish 0 "2 6`n"
    Break-Owner $b approved $yes '^62 3 1 7 2 .+\n$'
    Call-Lab afterApproval view $b "5`n" 0 $log.calls.approved.stdout
    Call-Lab commit live $b $finish 0 "3 1 9 1 2 1 7 1 7 2 17 1`n"
    Call-Lab twice live $b ($finish+$yes) 0 "3 6`n3 6`n"
    Check-Set $log.states.commit $log.states.twice 'commit once'
    Set-Reading $b 2 $other
    Set-Reading $b 3 $second
    Resolve-Next $b 2 '1 0 1 0 0 0'
    Resolve-Next $b 3 '17 2 3 4 5 1'
    Call-Lab revise live $b ($repair+"6`n5`n")
    Check-Set (Get-Inventory "$b\w") $base.slots 'equivalent seven records'
    Save-Slots $b complete
    # The old coherent snapshot still passes against its own old authority.
    Call-Lab rollback save $a "0`n" 0 $log.calls.save.stdout
    Call-Lab staleView view $a "5`n" 0 $log.calls.pending.stdout
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
