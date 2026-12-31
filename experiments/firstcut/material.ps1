# Provisioning and separate standard compiler references. No output offsets.
function Set-Project($d,$variant){
    $src=[IO.File]::ReadAllBytes("$seed\source")
    $at=88
    $bank=@{}
    foreach($i in 0..27){
        $p=4+3*$i
        $size=$src[$p]+256*$src[$p+1]+65536*$src[$p+2]
        if($i -in 0,7,8,11){$bank[$i]=[byte[]]$src[$at..($at+$size-1)]}
        $at+=$size
    }
    Confirm-Condition ($at -eq $src.Length) 'CCS1'
    $list=[Collections.Generic.List[byte[]]]::new()
    if($variant -in 7,8,10){
        $list.Add($bank[0])
        $parts='triage/trail','triage/choose'
        $plan='triage/trail.plan'
        $order=2,0,1
    }else{
        foreach($i in 7,8,11){$list.Add($bank[$i])}
        $parts='tally/offset','pulse/events','tally/main','tally/meter'
        $plan='tally/meter.plan'
        $order=5,2,6,0,4,1,3
    }
    foreach($file in $parts){$list.Add([IO.File]::ReadAllBytes("$homeDir\$file.cclng"))}
    New-Folder "$d\copy"
    New-Folder "$d\now"
    $actions=@(
        (0,'5-i','4-i'),(1,'epoch<=s[0]','epoch<s[0]'),(2,'size<=3524','size<=3520'),
        (3,'value*256','value*255'),(4,'buf[i]==45','buf[i]==46'),
        (5,'length==size+28','length==size+24'),(6,'fields==14','fields==13'),
        (1,'a+b<2','a+b<1'),(2,'12*f*f/n','10*f*f/n'),
        (2,'return total','return total+1'))
    foreach($i in 0..($list.Count-1)){
        $name='{0:d3}' -f $order[$i]
        $v=$list[$i]
        [IO.File]::WriteAllBytes("$d\copy\$name",$v)
        if($variant -ge 0 -and $variant -lt 10 -and $actions[$variant][0] -eq $i){
            $a=$actions[$variant]
            $text=$utf8.GetString($v)
            Confirm-Condition ($text.Contains($a[1]) -and $text.IndexOf($a[1]) -eq $text.LastIndexOf($a[1])) 'unique edit'
            $v=$utf8.GetBytes($text.Replace($a[1],$a[2]))
        }
        [IO.File]::WriteAllBytes("$d\now\$name",$v)
    }
    [IO.File]::WriteAllBytes("$d\job",[byte[]](@($list.Count)+$order+[IO.File]::ReadAllBytes("$homeDir\$plan")))
    Set-Permit $d $list.Count
}
function Stock-Image($tag,$d){
    $p="$out\stock-$tag"
    New-Folder $p
    $job=[IO.File]::ReadAllBytes("$d\job")
    foreach($i in 1..$job[0]){
        Copy-Input $d $p ('now/{0:d3}' -f $job[$i]) ([string][char](96+$i))
    }
    [IO.File]::WriteAllBytes("$p\plan",[byte[]]$job[($job[0]+1)..($job.Length-1)])
    Remember-World "stock-$tag-before" $p
    Run-Image "stock-$tag" $cc $p
    Remember-World "stock-$tag" $p
    $log.pe[$tag]=[Convert]::ToBase64String([IO.File]::ReadAllBytes("$p\linked.exe"))
}
