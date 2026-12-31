# Test provisioning only. The compiler consumes no prepared LA1 frame.
function Read-Old{
    $key='57CFEA19A4B15E8FE05505FF566547D24E50C3E6D39D58B4152B74ED99599AC8'
    $z=[IO.Compression.ZipFile]::OpenRead("$homeDir\docs\evidence\tally\inputs.zip")
    try{
        $stream=$z.GetEntry("$key/main.cclng").Open()
        $ms=[IO.MemoryStream]::new()
        try{$stream.CopyTo($ms);$old=$ms.ToArray()}finally{$stream.Dispose();$ms.Dispose()}
    }finally{$z.Dispose()}
    Confirm-Condition ((Get-Digest $old) -ceq $key) 'old'
    return ,$old
}
function Get-Approval($job){
    if($job -ge 3){
        return ,[byte[]]@(83,68,49,1,2,($job+25),0)
    }
    $r=Get-Content docs/evidence/latch/v01/result.json -Raw|ConvertFrom-Json -AsHashtable
    $original=[Convert]::FromBase64String($r.ref1)
    $edits=[byte[]]$original[($original.Length-507)..($original.Length-1)]
    return ,[byte[]](@(83,68,49,1,2,31,4)+$edits)
}
function Get-Route([int]$job,[int]$rights=31,[int]$epoch=9){
    switch($job){
        1 {$plan='tally/live.plan';$ids=7,8,10,11,13,28,29,30,31;$at=8}
        2 {$plan='tally/meter.plan';$ids=7,8,11,28,29,31,32;$at=5}
        3 {$plan='latch/main.plan';$ids=0,0,1,2,4,5,5,28;$at=7}
        4 {$plan='splice/main.plan';$ids=0,0,1,2,4,5,5,28,29;$at=8}
        default {throw 'job'}
    }
    return ,[byte[]](@(83,79,49,$job,1,2,$epoch,$rights,$ids.Count,$at)+$ids+[IO.File]::ReadAllBytes("$homeDir\$plan"))
}
function Set-Inputs($d,[int]$job,[byte[]]$old=$null,[int]$rights=31){
    New-Folder "$d\unit"
    Copy-Input $seed $d source
    [IO.File]::WriteAllBytes("$d\order",(Get-Route $job $rights))
    if($job -lt 3){
        Copy-Input tally $d offset.cclng unit/000
        Copy-Input pulse $d events.cclng unit/001
        if($job -eq 1){Copy-Input pulse $d loop.cclng unit/002}
        else{Copy-Input tally $d meter.cclng unit/004}
        if(!$old){$old=Read-Old}
        [IO.File]::WriteAllBytes("$d\unit\003",$old)
    }else{
        Copy-Input latch $d main.cclng unit/000
        if($job -eq 4){Copy-Input splice $d main.cclng unit/001}
    }
}
function Source-Bytes($job){
    $file=@('','tally/main','tally/main','latch/main','splice/main')[$job]
    return ,[IO.File]::ReadAllBytes("$homeDir\$file.cclng")
}
function Make-Delta($tag,[byte[]]$old,[byte[]]$new,[int]$unit,[int]$parentRev=1){
    $d="$out\$tag"
    New-Folder $d
    [IO.File]::WriteAllBytes("$d\old",$old)
    [IO.File]::WriteAllBytes("$d\new",$new)
    Remember-World "$tag-before" $d
    Call-Lab $tag diff $d "683`n$parentRev`n$($parentRev+1)`n$unit`n"
    $b=[IO.File]::ReadAllBytes("$d\delta")
    $log.deltas[$tag]=[Convert]::ToBase64String($b)
    return ,$b
}
function Wire([int]$job,[int]$op,[int]$epoch=9,[int]$parentRev=1){
    return "681`n$job`n$parentRev`n$($parentRev+1)`n$epoch`n$op`n"
}
function Step-Job($d,$tag,$job,$op,$state,$epoch=9,$fault=0,$who='',$parentRev=1){
    if(!$who){$who=if($op -in 0,4){'reader'}else{'issue'}}
    Remember-World "$tag-before" $d
    try{Call-Lab $tag $who $d (Wire $job $op $epoch $parentRev) $fault}
    finally{Remember-World $tag $d}
    if(!$fault){
        Confirm-Condition ($log.calls[$tag].stdout.StartsWith("682`n$op`n$state`n")) "$tag outcome"
    }
    if($state -ne 11){Check-Set $log.states["$tag-before"] $log.states[$tag] "$tag unchanged"}
}
