# External tooling only. Launch static images, relay bytes or inspect snapshots.
. "$PSScriptRoot\..\stride\support.ps1"
$repo="$homeDir\docs\evidence\proofpath"
$cap=Get-Content experiments/proofpath/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-ProofPath($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\proofpath\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
        if($r.Contains('pipe')){$script:used+=$r.pipe.native}
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    foreach($f in Get-ChildItem proofpath/*,experiments/proofpath/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\proofpath",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}


function Write-Project($kind,$dir){
    Copy-Input $seed $dir source
    Copy-Input proofpath $dir "$kind.plan" recipe
    $extra=@("pulse/events.cclng","stride/offset.cclng","stride/main.cclng","proofpath/common.cclng","proofpath/$kind.cclng")
    for($i=0;$i -lt $extra.Count;$i++){Copy-Input $homeDir $dir $extra[$i] ('add/{0:d3}' -f $i)}
    $sel="7`n11`n28`n29`n30`n30`n31`n32`n"
    [IO.File]::WriteAllText("$dir\make.ints","1`n"+$sel)
    [IO.File]::WriteAllText("$dir\check.ints","0`n"+$sel)
}
function Use-ProofPath($build){
    $built=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $built.ok 'prior build'
    $script:seed="$homeDir\target\proofpath\$build\seed"
    foreach($kind in 'agent','meter','judge'){
        Copy-Input "$homeDir\target\proofpath\$build\$kind" "$out\$kind" linked.exe
        $log.images[$kind]=$built.images[$kind]
        Confirm-Condition ((Get-Identity "$out\$kind\linked.exe") -ceq $log.images[$kind]) 'verified image'
    }
}
$g='37 1 6 0 1 2 0 1 5 3 1 0 2 2 2 2 5 3 3 0 3 6 4 3 5 1 5 0 4 10 6 4 1 0 6 2 2 0 2'
function New-View($dir){
    foreach($k in 'permit','data','obs','draft','end'){New-Folder "$dir\$k"}
}
function Epoch($dir,[int]$i,[int]$live,[int]$mask,$graph=$g,$rights='1 1 1 1',$revision=1,$pair='0 5'){
    $slot='{0:d3}' -f $i
    Confirm-Condition (!(Test-Path "$dir\permit\$slot")) 'fresh epoch'
    [IO.File]::WriteAllText("$dir\permit\$slot","661 19 $i 37 $revision $pair $live $mask $rights`n")
    if($null -ne $graph){[IO.File]::WriteAllText("$dir\data\$slot","$graph`n")}
}
function Set-Main($dir){
    New-View $dir
    Epoch $dir 0 1 0
    Epoch $dir 1 0 1
    Epoch $dir 2 0 5
    Epoch $dir 3 0 255
    Epoch $dir 4 1 0 "$g 0 5 1 7"
    Epoch $dir 5 1 0 ($g.Replace('0 1 2 0','0 1 3 0'))
    Epoch $dir 6 1 1 ($g.Replace('37 1 6','37 2 6')) '1 1 1 1' 2
    Epoch $dir 7 1 0 ($g.Replace('4 10 6','4 4 6'))
    Epoch $dir 8 1 0 ($g.Replace('0 1 2 0','0 1 2 7'))
    Epoch $dir 9 0 0
}
function Request-Lines([int]$mode,[int]$count){
    return ((0..($count-1)|ForEach-Object {"$_ $mode`n"}) -join '')
}
function Run-Series($label,$dir,$wire){
    try{
        foreach($kind in 'meter','agent','judge'){
            $tag="$label-$kind"
            Call-Lab $tag $kind $dir $wire
            if($kind -ne 'judge'){Confirm-Condition ($log.calls[$tag].stdout -ceq $wire) 'unaltered wire'}
            $wire=$log.calls[$tag].stdout
        }
    }finally{Save-Slots $dir $label}
}
