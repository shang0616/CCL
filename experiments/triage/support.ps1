# External tooling only. Launch static images, relay bytes or inspect snapshots.
. "$PSScriptRoot\..\stride\support.ps1"
$repo="$homeDir\docs\evidence\triage"
$cap=Get-Content experiments/triage/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Triage($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\triage\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    foreach($f in Get-ChildItem triage/*,experiments/triage/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\triage",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}



function Prepare-Role($kind,$dir){
    $ids=if($kind -eq 'build'){0,0,1,2,4,5,5,28,29}else{0,28,29}
    $rest=($ids|ForEach-Object{"$_`n"}) -join ''
    Copy-Input $seed $dir source
    Copy-Input triage $dir "$kind.cclng" add/000
    Copy-Input triage $dir choose.cclng add/001
    Copy-Input triage $dir "$kind.plan" recipe
    [IO.File]::WriteAllText("$dir\make.ints","1`n"+$rest)
    [IO.File]::WriteAllText("$dir\check.ints","0`n"+$rest)
}
function Compile-Triage($kind,$dir){
    Run-Image "$kind-make" $prep $dir ([IO.File]::ReadAllText("$dir\make.ints"))
    Run-Image "$kind-check" $prep $dir ([IO.File]::ReadAllText("$dir\check.ints")) 0 $log.calls["$kind-make"].stdout
    Run-Image "$kind-build" $cc $dir
    $log.images[$kind]=Get-Identity "$dir\linked.exe"
    Confirm-Condition ((@(Read-Imports "$dir\linked.exe") -join ',') -ceq (($apiNames|ForEach-Object{"KERNEL32.dll/$_"}) -join ',')) 'imports'
}
function Use-Triage($build){
    $r=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'prior build'
    $script:seed="$homeDir\target\triage\$build\seed"
    foreach($k in 'build','trail'){
        Copy-Input "$homeDir\target\triage\$build\$k" "$out\$k" linked.exe
        $log.images[$k]=$r.images[$k]
    }
}
function Invoke-Set($name,$kind,$d,$modes,$limit=2,$epoch=9,$rc=0){
    $before=Get-Inventory $d
    $log.states[$name]=$before
    foreach($mode in $modes){
        $quota=if($mode -eq 4){([IO.File]::ReadAllBytes("$d\permit"))[4]}else{$limit}
        $policy=if($mode -eq 4){0}else{$mode}
        $request="690`n$epoch`n$policy`n$quota`n"
        $tag="$name-$mode"
        $exe="$out\$kind\linked.exe"
        Confirm-Condition ((Get-Identity $exe) -ceq $log.images[$kind]) 'role'
        Run-Image $tag $exe $d $request $rc
        Check-Set (Get-Inventory $d) $before $tag
        $log.calls[$tag].unchanged=$true
    }
}
