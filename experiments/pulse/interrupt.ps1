function Pause-Client($dir,$tag,$lines,$expected,$replace=$false){
    Check-Limit
    $job=New-Native $live $dir
    $inputBytes=$utf8.GetBytes($lines)
    $arrived=$false
    try{
        $stream=$job.p.StandardInput.BaseStream
        $stream.Write($inputBytes);$stream.Flush()
        while(!$job.p.HasExited -and $job.timer.ElapsedMilliseconds -lt 4000 -and $job.data.Length -lt $expected.Length){Start-Sleep -Milliseconds 5}
        $arrived=(!$job.p.HasExited) -and $utf8.GetString($job.data.ToArray()) -ceq $expected
        if($arrived -and $replace){
            # Synthetic private fixture only. Replace one slot with a different
            # valid record, leaving count/length unchanged during a blocked read.
            $log.before=Get-Inventory "$dir\w"
            [IO.File]::Copy("$out\alt\w\001","$dir\w\001",$true)
            $log.after=Get-Inventory "$dir\w"
            $tail=$utf8.GetBytes("1 $three`n")
            $inputBytes=[byte[]]($inputBytes+$tail)
            Send-Bytes $job $tail
        }
    }finally{
        if(!$job.p.HasExited -and !($replace -and $arrived)){$job.p.Kill()}
        [void](Complete-Call $job $tag $inputBytes)
    }
    $call=$log.calls[$tag]
    $call.visible_before_eof=$arrived
    $call.killed=!$replace
    Confirm-Condition ($arrived -and $call.stdout -ceq $expected -and $call.exit -ne 0) $tag
    if($replace){Confirm-Condition ($call.exit -eq 2) 'fork refusal'}
}
function Test-Live{
    $r=New-Lab interrupted
    $rows=$log.calls.flow.stdout.Split("`n")
    $early=($rows[0..2] -join "`n")+"`n3 12 21 2 1`n"
    Pause-Client $r kill ($start+"5 1 $bag`n5 8 $other") $early
    $log.prefix=Get-Inventory "$r\w"
    Confirm-Condition ($log.prefix.Count -eq 4) 'committed prefix'
    Run-Image continue $live $r ("5 8 $bag`n"+$repair) 0 $log.calls.flow.stdout.Substring((($rows[0..2] -join "`n")+"`n").Length)
    Check-World $r
    $log.continued=Get-Inventory "$r\w"
    $r=New-Lab alt
    Run-Image alternate $live $r "1 $two`n"
    $r=New-Lab swap
    Pause-Client $r fork "1 $one`n" ($rows[0]+"`n") $true
    Check-World $r $log.after
    Run-Image coldFork $watcher $r "0 21 2`n0 9 1`n" 0 "1 0 21 2 0 0 1 1 1 0 -1 0`n1 6`n"
    Copy-Input $demo $r anchor
    Run-Image detectFork "$root\bin\check.exe" $r '' 0 "4`n1`n7`n0`n1`n0`n0`n0`n"
    $r=New-Lab gap
    Copy-Input $demo $r w/002
    Run-Image hole $live $r "1 $one`n" 2 ''
    $r=New-Lab corrupt
    $raw=[IO.File]::ReadAllBytes("$demo\w\001");$raw[28]=$raw[28] -bxor 1
    [IO.File]::WriteAllBytes("$r\w\001",$raw)
    Run-Image damaged $live $r "0 9 1`n" 2 ''
    $r=New-Lab lines
    Run-Image capped $live $r (("0 9 1`n"*32)+"1 $one`n") 2 ("0 6`n"*32)
    Confirm-Condition ((Get-Inventory "$r\w").Count -eq 1) 'line limit'
}
