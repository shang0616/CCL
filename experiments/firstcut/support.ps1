# External tooling only. Launch static images, relay bytes or inspect snapshots.
. "$PSScriptRoot\..\stride\support.ps1"
$repo="$homeDir\docs\evidence\firstcut"
$cap=Get-Content experiments/firstcut/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-FirstCut($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\firstcut\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    foreach($f in Get-ChildItem firstcut/*,experiments/firstcut/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\firstcut",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}



function Prepare-Role($kind,$dir){
    $ids=if($kind -eq 'build'){0,0,1,2,4,5,5,28,29}else{0,28,29}
    $rest=($ids|ForEach-Object{"$_`n"}) -join ''
    Copy-Input $seed $dir source
    $part=if($kind -eq 'build'){'build'}else{'trail'}
    $end=if($kind -eq 'capture'){'capture'}else{'kernel'}
    Copy-Input firstcut $dir "$part.cclng" add/000
    Copy-Input firstcut $dir "$end.cclng" add/001
    Copy-Input firstcut $dir "$kind.plan" recipe
    [IO.File]::WriteAllText("$dir\make.ints","1`n"+$rest)
    [IO.File]::WriteAllText("$dir\check.ints","0`n"+$rest)
}
function Compile-FirstCut($kind,$dir){
    Run-Image "$kind-make" $prep $dir ([IO.File]::ReadAllText("$dir\make.ints"))
    Run-Image "$kind-check" $prep $dir ([IO.File]::ReadAllText("$dir\check.ints")) 0 $log.calls["$kind-make"].stdout
    Run-Image "$kind-build" $cc $dir
    $log.images[$kind]=Get-Identity "$dir\linked.exe"
    Confirm-Condition ((@(Read-Imports "$dir\linked.exe") -join ',') -ceq (($apiNames|ForEach-Object{"KERNEL32.dll/$_"}) -join ',')) 'imports'
}
function Use-FirstCut($build){
    $r=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'prior build'
    $script:seed="$homeDir\target\firstcut\$build\seed"
    foreach($k in 'build','trail','capture'){
        Copy-Input "$homeDir\target\firstcut\$build\$k" "$out\$k" linked.exe
        $log.images[$k]=$r.images[$k]
    }
}

function Invoke-Review($kind,$tag,$dir,$modes,$epoch=11,$credit=8){
    $before=Get-Inventory $dir
    $log.states[$tag]=$before
    $exe="$out\$kind\linked.exe"
    Confirm-Condition ((Get-Identity $exe) -ceq $log.images[$kind]) 'image'
    foreach($mode in $modes){
        $fee=if($mode -eq 4){2+3*([IO.File]::ReadAllBytes("$dir\permit")[3])}else{$credit}
        $name="$tag-$mode"
        Run-Image $name $exe $dir "701`n$epoch`n$mode`n$fee`n"
        Check-Set (Get-Inventory $dir) $before $name
        $log.calls[$name].unchanged=$true
    }
}
function Set-Permit($dir,[int]$slots,[int]$level=2,[int]$source=2,[int]$blocked=-1,[int]$class=0){
    $d=[byte[]](@(71,1,11,$slots,(2+3*$slots),$level,$source)+@(2)*$slots)
    if($blocked -ge 0){$d[7+$blocked]=$class}
    [IO.File]::WriteAllBytes("$dir\permit",$d)
}
function Read-Compiler($build){
    $script:cc="$homeDir\target\firstcut\$build\seed\bin\ccl.exe"
    Confirm-Condition ((Get-Identity $cc) -ceq $base.station['ccl.exe']) 'compiler'
}
