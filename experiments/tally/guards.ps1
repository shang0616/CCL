param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\continuity.ps1"
function Copy-World($a,$b){
    foreach($k in (Get-Inventory $a).Keys){Copy-Input $a $b $k}
    foreach($k in 'ask','end','bill','w','sample'){New-Folder "$b\$k"}
}
function Test-Replacement($tag,$from,$slot,$replacement){
    $otherDir="$out\$tag"
    Copy-World $from $otherDir
    [IO.File]::Copy($replacement,"$otherDir\$slot",$true)
    $before=Get-Inventory $otherDir
    Call-Lab $tag live $otherDir "5`n6`n" 2 ''
    Check-Set $before $log.states[$tag] $tag
}
Open-Tally $Run
try{
    Use-Images
    $r=New-World main
    Call-Lab init live $r $start
    Call-Lab issue live $r "6`n"
    $ticket=$log.calls.issue.stdout
    $cancel=Command-Key $ticket 7
    $approve=Command-Key $ticket 8
    $commit=Command-Key $ticket 9
    $bad=$ticket.Trim().Split(' ')
    $bad[3]=[string](([int]$bad[3]+1)%256)
    $wrong=($bad -join ' ')+"`n"
    Call-Lab misdirect meter $r $wrong 2 ''
    Call-Lab forged live $r ((Command-Key $wrong 7)+"3 2 9 1 1`n1 $three`n5 8 $first`n") 0 ("2 6`n"*4)
    Call-Lab denied view $r ("6`n"+$cancel+$approve+$commit+"1 $three`n") 0 ("2 4`n"*5)
    foreach($tag in 'misdirect','forged','denied'){Check-Set $log.states.issue $log.states[$tag] $tag}
    $fork=New-World fresh
    Call-Lab parallel live $fork ($start+"6`n")
    $altWire=$log.calls.parallel.stdout.Split("`n")[2]+"`n"
    Confirm-Condition ($altWire -cne $ticket) 'unexpected equal tokens'
    Set-Reading $fork 1 $first
    Call-Lab foreign meter $fork $ticket 2 ''
    Call-Lab foreignBill meter $fork $altWire
    $different=New-World different
    Call-Lab changed live $different ("1 $one`n1 $three`n6`n")
    Test-Replacement scope $r w/002 "$different\w\002"
    $otherLab="$out\wrongReading"
    Copy-World $r $otherLab
    Set-Reading $otherLab 1 $other
    Call-Lab wrongReading meter $otherLab $ticket 2 ''
    Confirm-Condition (!(Test-Path "$otherLab\bill\000")) 'wrong fixture'
    $unanswered="$out\unanswered"
    Copy-World $r $unanswered
    Call-Lab cancelBefore live $unanswered $cancel
    Affirm-Status cancelBefore 5 1 2
    Set-Reading $unanswered 1 $first
    Call-Lab expired meter $unanswered $ticket 2 ''
    Confirm-Condition (!(Test-Path "$unanswered\bill\000")) 'late action'
    Set-Reading $r 1 $first
    Call-Lab paid meter $r $ticket
    Test-Replacement swappedBill $r bill/000 "$fork\bill\000"
    Test-Replacement swappedAsk $r ask/000 "$fork\ask\000"
    $peer="$out\otherFixture"
    Copy-World $r $peer
    [IO.File]::WriteAllText("$peer\sample\000","$one 1 1 1 1 1 1 1`n")
    Call-Lab cached meter $peer $ticket 0 "72 1 1 2 3 4 5 17`n"
    Confirm-Condition ($log.states.cached['bill/000'] -ceq $log.states.paid['bill/000']) 'resampling'
    # A cancelled paid request is not reusable evidence. Recomputing the same
    # question under a fresh id is another paid operation at this endpoint.
    Call-Lab cancelAfter live $r $cancel
    Affirm-Status cancelAfter 5 1 2
    Call-Lab late live $r ($approve+$commit+"0 9 1`n") 0 ("2 6`n"*2+"2 0 9 1 0 0 7 1 7 0 -1 0`n")
    Call-Lab repeated live $r "6`n"
    $new=$log.calls.repeated.stdout
    Confirm-Condition ($new.EndsWith("9 1 1`n") -and $new.StartsWith('61 2 2 ')) 'same choice, fresh allocation'
    Set-Reading $r 2 $first
    Call-Lab secondCharge meter $r $new 0 $log.calls.paid.stdout.Replace('71 1 ','71 2 ')
    Call-Lab wrongApproval live $r ($approve+$commit) 0 "2 6`n2 6`n"
    Call-Lab freshCommit live $r ((Command-Key $new 8)+(Command-Key $new 9)+"5`n")
    Confirm-Condition ($log.states.freshCommit['w/003'] -ceq $base.slots['003']) 'matching recomputed outcome'
    Save-Slots $r recomputed
    Test-Replacement swappedEnd $r end/001 "$unanswered\end\000"
    $ghost=New-World ghost
    foreach($i in 1..3){Copy-Input $r $ghost "w/00$i"}
    Call-Lab orphan live $ghost "5`n" 2 ''
    # Exhaust credits using only cancelled reservations in a different lab.
    $limit=New-World budget
    Call-Lab first live $limit "1 $one`n6`n"
    $line=$log.calls.first.stdout.Split("`n")[1]+"`n"
    for($i=1;$i -le 8;$i++){
        $no=Command-Key $line 7
        Call-Lab "debit$i" live $limit ($no+"6`n")
        Affirm-Status "debit$i" 5 $i 1
        $line=$log.calls["debit$i"].stdout.Split("`n")[1]+"`n"
    }
    Confirm-Condition ($line -ceq "1 8`n") 'overdraw'
    Call-Lab exhausted live $limit "6`n5`n"
    Check-Set $log.states.debit8 $log.states.exhausted 'restart credit'
    Save-Slots $limit retired
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
