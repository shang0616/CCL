# External tooling only. Launch static images, relay bytes or inspect snapshots.
. "$PSScriptRoot\..\tally\support.ps1"
$repo="$homeDir\docs\evidence\stride"
$cap=Get-Content experiments/stride/contract.json -Raw|ConvertFrom-Json -AsHashtable
$scope="641 41 7 8 $one 3 3 $two 3 3`n"
function Open-Stride($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\stride\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    foreach($f in Get-ChildItem stride/*,experiments/stride/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\stride",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}

function Write-Project($kind,$dir){
    Copy-Input $seed $dir source
    Copy-Input stride $dir "$kind.plan" recipe
    $extra=@("stride/$kind.cclng","stride/offset.cclng","pulse/events.cclng","pulse/loop.cclng","stride/main.cclng")
    for($i=0;$i -lt $extra.Count;$i++){Copy-Input $homeDir $dir $extra[$i] ('add/{0:d3}' -f $i)}
    $sel="7`n8`n28`n11`n13`n29`n30`n31`n32`n"
    [IO.File]::WriteAllText("$dir\make.ints","1`n"+$sel)
    [IO.File]::WriteAllText("$dir\check.ints","0`n"+$sel)
}
function Compile-Lab($kind,$dir){
    if(Test-Path "$dir\recipe"){
        Run-Image "$kind-make" $prep $dir ([IO.File]::ReadAllText("$dir\make.ints"))
        Run-Image "$kind-check" $prep $dir ([IO.File]::ReadAllText("$dir\check.ints")) 0 $log.calls["$kind-make"].stdout
    }
    Run-Image "$kind-build" $cc $dir
    $exe="$dir\linked.exe"
    $log.images[$kind]=Get-Identity $exe
    $expected=@($apiNames|ForEach-Object{"KERNEL32.dll/$_"})
    if($kind -in 'agent','meter','judge'){$expected+='bcrypt.dll/BCryptGenRandom'}
    Confirm-Condition ((@(Read-Imports $exe) -join ',') -ceq ($expected -join ',')) "$kind imports"
}
function Build-Lab{
    Start-Lab
    foreach($kind in 'agent','meter','judge'){
        Write-Project $kind "$out\$kind"
        Compile-Lab $kind "$out\$kind"
    }
}

function New-Trial($name,$policy=$scope,$samples=@($first,$other,$second)){
    $dir=New-World $name
    [IO.File]::WriteAllText("$dir\permit",$policy)
    for($i=0;$i -lt $samples.Count;$i++){Set-Reading $dir ($i+1) $samples[$i]}
    return $dir
}
function Use-Stride($build){
    $built=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $built.ok 'prior build'
    $script:seed="$homeDir\target\stride\$build\seed"
    foreach($kind in 'agent','meter','judge'){
        Copy-Input "$homeDir\target\stride\$build\$kind" "$out\$kind" linked.exe
        $log.images[$kind]=$built.images[$kind]
        Confirm-Condition ((Get-Identity "$out\$kind\linked.exe") -ceq $log.images[$kind]) 'verified image'
    }
}
function Confirm-First($dir){
    foreach($i in 0..5){
        $id='{0:d3}' -f $i
        Confirm-Condition ((Get-Identity "$dir\w\$id") -ceq $base.slots[$id]) "legacy $id"
    }
}
