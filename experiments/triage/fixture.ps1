# Only material provisioning. No failing mask or query advice is supplied.
function Read-Materials{
    $s=[IO.File]::ReadAllBytes("$seed\source")
    $at=88
    $script:units=@{}
    foreach($id in 0..27){
        $i=4+3*$id
        $size=$s[$i]+256*$s[$i+1]+65536*$s[$i+2]
        if($id -in 7,8,10,11,13,14){
            $units[$units.Count]=[byte[]]$s[$at..($at+$size-1)]
        }
        $at+=$size
    }
    Confirm-Condition ($at -eq $s.Length) 'ccs'
    foreach($name in 'tally/offset','pulse/events','pulse/loop','tally/main','tally/meter','pulse/dialog'){
        $units[$units.Count]=[IO.File]::ReadAllBytes("$homeDir/$name.cclng")
    }
    $script:ids=@((0,1,2,3,4,6,7,8,9),(0,1,3,6,7,9,10),(0,1,2,3,4,5,7,8,11))
    $script:plans='tally/live','tally/meter','pulse/dialog'
}
function Save-Port($dir,$family,$index,[byte[]]$bytes){
    New-Folder "$dir\$family"
    [IO.File]::WriteAllBytes(("$dir\$family\{0:d3}" -f $index),$bytes)
}
function Set-World($d,$change,$reverse=0){
    [IO.File]::WriteAllBytes("$d\permit",[byte[]](@(69,1,9,3,12,12)+@(2)*12))
    $edits=@(
        ('high>7','high>6'),('v>64','v>63'),('return 1','return 0'),
        ('count<=320','count<=319'),('words<=2644','words<=2643'),('n<240','n<239'),
        ('x<=1000000008','x<=1000000007'),('i-start>=6','i-start>=5'),('d[1]>8','d[1]>7'),
        ('size>=60','size>=61'),('q<=8','q<=7'),('n==240','n==239'),('lines<32','lines<23'))
    $hit=if($change -eq 12){9}else{$change}
    foreach($i in 0..11){
        $slot=if($reverse){11-$i}else{$i}
        $bytes=$units[$i]
        Save-Port $d copy $slot $bytes
        if($i -eq $hit){
            $pair=$edits[$change]
            $bytes=$utf8.GetBytes($utf8.GetString($bytes).Replace($pair[0],$pair[1]))
            Confirm-Condition ((Get-Digest $bytes) -cne (Get-Digest $units[$i])) 'edit'
        }
        Save-Port $d now $slot $bytes
    }
    foreach($j in 0..2){
        $list=@($ids[$j]|ForEach-Object{if($reverse){11-$_}else{$_}})
        $plan=[IO.File]::ReadAllBytes("$homeDir/$($plans[$j]).plan")
        Save-Port $d job $j ([byte[]](@($list.Count)+$list+$plan))
        Save-Port $d gold $j $gold[$j]
    }
}
function Read-Gold($run){
    $r=Get-Content "$repo\$run\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'stock'
    $script:gold=@{}
    foreach($j in 0..2){$gold[$j]=[Convert]::FromBase64String($r.gold[$j])}
}
