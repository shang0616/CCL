# External tooling only. Launch static images, relay bytes or inspect snapshots.
. "$PSScriptRoot\..\stride\support.ps1"
$repo="$homeDir\docs\evidence\weave"
$cap=Get-Content experiments/weave/contract.json -Raw|ConvertFrom-Json -AsHashtable
$scope="651 41 7 6 10 0 0 2 20 0 0 1 30 1 2 1 40 1 0 1 50 3 0 1 60 0 0 1`n"
$sensors=@("5 55 4","4 43 2","6 60 9","3 33 8","1 10 3","3 30 5","5 58 6","2 20 0")
function Open-Weave($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\weave\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    foreach($f in Get-ChildItem weave/*,experiments/weave/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\weave",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}

function Write-Project($kind,$dir){
    Copy-Input $seed $dir source
    Copy-Input weave $dir "$kind.plan" recipe
    $extra=@("pulse/events.cclng","stride/offset.cclng","stride/main.cclng","weave/$kind.cclng","weave/main.cclng")
    for($i=0;$i -lt $extra.Count;$i++){Copy-Input $homeDir $dir $extra[$i] ('add/{0:d3}' -f $i)}
    $sel="7`n11`n28`n29`n30`n30`n30`n31`n32`n"
    [IO.File]::WriteAllText("$dir\make.ints","1`n"+$sel)
    [IO.File]::WriteAllText("$dir\check.ints","0`n"+$sel)
}
function Set-World($dir,$plan=$scope,$samples=$sensors){
    foreach($k in 'loss','open','ask','bill','end','done','sample'){New-Folder "$dir\$k"}
    [IO.File]::WriteAllText("$dir\permit",$plan)
    for($i=0;$i -lt $samples.Count;$i++){Set-Reading $dir ($i+1) $samples[$i]}
}
function New-Trial($name,$policy=$scope,$samples=$sensors){
    $dir="$out\$name"
    Set-World $dir $policy $samples
    return $dir
}
function Fork-Trial($src,$name){
    $dir="$out\$name"
    foreach($k in 'loss','open','ask','bill','end','done','sample'){New-Folder "$dir\$k"}
    foreach($key in (Get-Inventory $src).Keys){Copy-Input $src $dir $key}
    return $dir
}
function Use-Weave($build){
    $built=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $built.ok 'prior build'
    $script:seed="$homeDir\target\weave\$build\seed"
    foreach($kind in 'agent','meter','judge'){
        Copy-Input "$homeDir\target\weave\$build\$kind" "$out\$kind" linked.exe
        $log.images[$kind]=$built.images[$kind]
        Confirm-Condition ((Get-Identity "$out\$kind\linked.exe") -ceq $log.images[$kind]) 'verified image'
    }
}
