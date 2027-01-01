# External harness, no decisions. The corpus and checker are separate closed builds.
. "$PSScriptRoot\..\firstcut\support.ps1"
$repo="$homeDir\docs\evidence\pairstep"
$cap=Get-Content experiments/pairstep/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-PairStep($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\pairstep\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{};priorCalls=$used}
    foreach($f in Get-ChildItem pairstep/*,experiments/pairstep/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\pairstep",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}



function Get-Owner($tag){
    $root="$homeDir\target\pairstep\$tag"
    $r=Get-Content "$repo\$tag\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'closed build'
    foreach($k in $r.images.Keys){
        Confirm-Condition ((Get-Identity "$root\$k\linked.exe") -ceq $r.images[$k]) 'owner image'
    }
    $script:owner=$root
    $script:log.images=$r.images
    $script:log.owner=$tag
}
function Test-Pair($tag,$dir,$task){
    $log.states[$tag]=Get-Inventory $dir
    Run-Image $tag "$owner\check\linked.exe" $dir "770`n$task`n"
    Check-Set (Get-Inventory $dir) $log.states[$tag] 'read only'
}
