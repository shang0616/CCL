# Test owner only. Materialize the independent version archive from an older
# full module and the four edited spans. No result or decision is included.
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
function U24($ms,[int]$n){
    $ms.Write([BitConverter]::GetBytes($n),0,3)
}
function New-ArchiveBytes([int]$id){
    $s=[IO.File]::ReadAllBytes("$seed\source")
    $where=@(88)
    foreach($i in 0..27){
        $at=4+3*$i
        $where+=$where[-1]+[int]$s[$at]+256*$s[$at+1]+65536*$s[$at+2]
    }
    Confirm-Condition ($where[-1] -eq $s.Length) 'source size'
    $edits=@(@(867,62,867,62),@(4594,22,4594,22),@(4984,32,4984,19),@(5037,0,5024,368))
    if($id -eq 1){
        $recipe='tally/live.plan';$at=8;$parts=7,8,10,11,13,'tally/offset','pulse/events','pulse/loop','old'
    }elseif($id -eq 2){
        $recipe='tally/meter.plan';$at=5;$parts=7,8,11,'tally/offset','pulse/events','old','tally/meter'
    }else{
        $recipe='latch/main.plan';$at=7;$parts=0,0,1,2,4,5,5,'latch/main';$edits=@()
    }
    $plan=[IO.File]::ReadAllBytes("$homeDir\$recipe")
    $ms=[IO.MemoryStream]::new()
    try{
        $ms.Write([byte[]]@(76,65,49,$id,2,$parts.Count,$at,$edits.Count))
        $ms.Write([BitConverter]::GetBytes($plan.Length),0,2)
        $ms.Write($plan)
        foreach($p in $parts){
            if($p -is [int]){$data=[byte[]]$s[$where[$p]..($where[$p+1]-1)]}
            elseif($p -eq 'old'){$data=Read-Old}
            else{$data=[IO.File]::ReadAllBytes("$homeDir\$p.cclng")}
            U24 $ms $data.Length
            $ms.Write($data)
        }
        if($edits.Count){
            $full=[IO.File]::ReadAllBytes("$homeDir\tally\main.cclng")
            foreach($edit in $edits){
                U24 $ms $edit[0]
                U24 $ms $edit[1]
                U24 $ms $edit[3]
                $ms.Write($full,$edit[2],$edit[3])
            }
        }
        return ,$ms.ToArray()
    }finally{$ms.Dispose()}
}
function Set-Case($dir,$id=1,$mask=15,$epoch=7){
    New-Folder "$dir\add"
    [IO.File]::WriteAllBytes("$dir\archive",(New-ArchiveBytes $id))
    [IO.File]::WriteAllBytes("$dir\grant",[byte[]]@(76,71,49,$id,2,$epoch,$mask))
}
function Set-Repair($dir){
    New-Folder "$dir\lib"
    $saved=Get-Content "$homeDir\docs\evidence\proofpath\v10\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($k in 'gate','head','packet','lib/000','lib/002'){
        [IO.File]::WriteAllBytes("$dir\$k",[Convert]::FromHexString($saved.replaced[$k]))
    }
}
function Wire([int]$id,[int]$op,[int]$epoch=7){
    return "671`n$id`n2`n$epoch`n$op`n"
}
function Invoke-Decision($dir,$tag,$op,$code,$id=1,$epoch=7,$fault=0,$kind=''){
    if(!$kind){$kind=if($op -in 1,2){'issue'}else{'reader'}}
    Remember-World "$tag-before" $dir
    try{Call-Lab $tag $kind $dir (Wire $id $op $epoch) $fault}
    finally{Remember-World $tag $dir}
    if($fault -eq 0){
        Confirm-Condition ($log.calls[$tag].stdout.StartsWith("672`n$op`n$code`n")) "$tag outcome"
    }
    if($code -ne 11){Check-Set $log.states["$tag-before"] $log.states[$tag] "$tag no writes"}
}
function Repair-Source($dir,$tag){
    Remember-World "$tag-before" $dir
    Call-Lab $tag restore $dir '' 0 "666 123 7615`n"
}
function Save-Product($tag,$dir){
    $bytes=[IO.File]::ReadAllBytes("$dir\built")
    $log[$tag]=[Convert]::ToBase64String($bytes)
    return Get-Digest $bytes
}
