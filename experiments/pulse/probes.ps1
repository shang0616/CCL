# Separate runs and fixtures. Nothing here is part of the delivered program.
function Check-World($dir,$expected=$log.slots){
    Check-Set (Get-Inventory "$dir\w") $expected 'world'
    Check-Set (Get-Inventory "$dir\p") (Get-Inventory "$root\demo\p") 'other domain'
}
function Compare-Steps{
    $r=New-Lab steps
    $operations=@("1 $one","1 $two",'2 9 1 1 1 2 3 4 5 17','2 21 2 1 1 0 1 0 0 0','2 9 1 2 17 2 3 4 5 1',
        '3 9 1 2','0 9 1','4 9 1 2','0 21 2')
    $rows=$log.calls.flow.stdout.Trim().Split("`n")
    $prefix="0`n0`n";$n=0;$index=0
    $log.steps=@()
    foreach($op in $operations){
        $index++
        $parts=$op.Split(' ')
        $request=$prefix+([string]($parts.Length+1))+"`n$n`n"+$op.Replace(' ',"`n")+"`n"
        $exe=if($parts[0] -in '1','0'){'view'}else{'observe'}
        Run-Image "s$index" "$root\bin\$exe.exe" $r $request
        $prefix=$log.calls["s$index"].stdout
        $legacy=$prefix.Split("`n")
        $row=$rows[($index-1+[int]($index -gt 5))].Split(' ')
        Confirm-Condition (($legacy[1..10] -join ' ') -ceq ($row[0,1,2,3,6,7,8,9,10,11] -join ' ')) "answer step $index"
        $n=[int]$legacy[1]
        $log.steps+=@($legacy[1..10] -join ' ')
    }
    Check-World $r
    $log.reference=Get-Inventory "$r\w"
}
function Test-Offers{
    $r=New-Lab reversed
    Run-Image reverse $live $r (($start+"5 8 $first $other $second $extra`n"+$repair).Replace("`n","`r`n")) 0 $log.calls.flow.stdout
    Check-World $r
    $r=New-Lab changed
    $low="$one 1 7 2 3 4 5 1"
    Run-Image changed $live $r ($start+"5 8 $extra $second $other $low`n")
    Confirm-Condition ($log.calls.changed.stdout.EndsWith("4 10 0 0 0`n") -and !(Test-Path "$r\w\005")) 'no unnecessary second'
    $r=New-Lab blocked
    $before="1 $three`n"+$start
    Run-Image blocked $live $r ($before+"5 0 $bag`n5 2 $bag`n5 1 $bag`n5 8 $bag`n")
    Confirm-Condition ($log.calls.blocked.stdout.EndsWith("6 11 4 3 1`n6 11 4 3 1`n")) 'no blocking'
    $r=New-Lab wrong
    Run-Image init $live $r $start
    $initial=Get-Inventory "$r\w"
    $bad=@("5 8 $first $first",("5 8 $first "+$other.Replace('21 2','21 1')),("5 8 $first "+$other.Replace('21 2 2 4','21 2 2 0')),
        ("5 8 $first "+$other.Replace('1 -1 0 0 1','1 -1 0 1 1')),"5 8 $first $other 2","5 8 $first $two 1 2 0 0 0 0 0","5 9 $bag",
        "5 1 $one 3 1 1 1 1 1 1","5 8 $bag $bag $other",'2 9 1 1 1 2 3 4 5 17','05 1','5  1','5 1 ','5 -0','5 1x','5 1000000','','3 0 9 1 2','3 2 9 1 2','0 9 2')
    $want=@(5,6,6,6,5,5,5,5,5,5,5,5,5,5,5,5,5,3,6,6)
    Run-Image wrong $live $r (($bad -join "`n")+"`n") 0 (($want|ForEach-Object {"2 $_`n"}) -join '')
    Run-Image partial $live $r "5 3 $first" 1 ''
    Check-World $r $initial
    Run-Image finish $live $r ("5 8 $bag`n"+$repair)
    Check-World $r
    Run-Image retry $live $r "5 8 $bag`n5 8 $low`n4 7 9 1 2`n3 5 9 1 1`n" 0 "7 10 0 0 0`n7 7`n7 2 9 1 4 2 7 1 7 3 -1 3`n7 3`n"
    Run-Image denied $watcher $r "1 $three`n5 8 $bag`n3 7 9 1 1`n4 7 9 1 1`n0 9 1`n" 0 "7 4`n7 4`n7 4`n7 4`n7 0 9 1 0 0 7 1 7 3 -1 3`n"
    Check-World $r
    Run-Image epoch $live $r "1 9 2 1 4 1 2 3 4 5 17`n0 9 1`n5 8 $bag`n3 8 9 1 1`n5 1`n"
    Confirm-Condition ($log.calls.epoch.stdout.EndsWith("8 6`n8 6`n8 11 9 2 1`n")) 'old epoch'
    $r=New-Lab withdrawn
    Run-Image withdrawn $live $r ("1 $one`n5 1 $first`n3 2 9 1 1`n5 8 $first $second`n0 9 1`n")
    Confirm-Condition ($log.calls.withdrawn.stdout.EndsWith("3 10 0 0 0`n3 0 9 1 0 0 7 1 7 0 -1 0`n")) 'no resurrection'
    $r=New-Lab port
    foreach($letter in 'a','b','c','d','e','f','g','h'){Copy-Input "$out\live" "$out\readonly" $letter}
    Copy-Input "$out\watch" "$out\readonly" plan
    Run-Image compileRO $cc "$out\readonly"
    Run-Image portDenied "$out\readonly\linked.exe" $r "1 $one`n" 9 ''
    Confirm-Condition ((Get-Inventory "$r\w").Count -eq 1) 'port'
}
function Compare-Recovery{
    $r="$out\resume"
    Run-Image save "$root\bin\save.exe" $demo '' 0 "7`n0`n"
    Copy-Input $demo $r anchor
    New-Folder "$r\w";New-Folder "$r\p"
    Run-Image restore "$root\bin\restore.exe" $r '' 0 "7`n0`n"
    Run-Image compare "$root\bin\check.exe" $r '' 0 "1`n7`n7`n7`n1`n0`n0`n0`n"
    Check-World $r
    $log.restored=Get-Inventory $r
    Run-Image resume $live $r "0 9 1`n3 7 9 1 1`n0 9 1`n"
    Confirm-Condition ($log.calls.resume.stdout.EndsWith("8 0 9 1 0 0 7 1 7 2 17 2`n")) 'active B'
    Run-Image advanced "$root\bin\check.exe" $r '' 0 "2`n8`n7`n7`n1`n0`n0`n0`n"
}
