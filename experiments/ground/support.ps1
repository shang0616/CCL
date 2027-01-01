# External harness, no decisions. The corpus and checker are separate closed builds.
. "$PSScriptRoot\..\firstcut\support.ps1"
$repo="$homeDir\docs\evidence\ground"
$cap=Get-Content experiments/ground/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Ground($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\ground\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.PSBase.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{};priorCalls=$used}
    foreach($f in Get-ChildItem ground/*,experiments/ground/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\ground",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}





$roles='match','intake','derive','inspect','direct'
function Get-Actors($name){
    $r=Get-Content "$repo\$name\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'build'
    $script:root="$homeDir\target\ground\$name"
    foreach($k in $roles){
        Confirm-Condition ((Get-Identity "$root\$k\linked.exe") -ceq $r.images[$k]) 'non-stationary build'
    }
    $log.images=$r.images
    $log.owner=$name
}
function New-WorldDir($d){
    New-Folder "$d\raw"
    New-Folder "$d\view"
}
function Save-Frame($d,$name){
    $snap=Get-Inventory $d
    $log.states[$name]=$snap
    foreach($item in $snap.Keys){
        $dst="$out\records\$($snap[$item])"
        if(!(Test-Path -LiteralPath $dst)){Copy-Input $d "$out\records" $item $snap[$item]}
    }
}
function Invoke-Flow($d,$tag,[string]$wire,$count=3){
    $msg=$utf8.GetBytes($wire)
    for($i=1;$i -le $count;$i++){
        $k=$roles[$i]
        Check-Limit
        $msg=Invoke-Native "$root\$k\linked.exe" $d "$tag-$k" $msg text @(0)
    }
    Save-Frame $d $tag
}
function Format-Wire($nums){return ($nums -join "`n")+"`n"}
