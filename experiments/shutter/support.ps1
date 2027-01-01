# External harness, no decisions. The corpus and checker are separate closed builds.
. "$PSScriptRoot\..\firstcut\support.ps1"
$repo="$homeDir\docs\evidence\shutter"
$cap=Get-Content experiments/shutter/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Shutter($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\shutter\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{};priorCalls=$used}
    foreach($f in Get-ChildItem shutter/*,experiments/shutter/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\shutter",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}




$parentRun=Get-Content docs/evidence/pairstep/v03/result.json -Raw|ConvertFrom-Json -AsHashtable
$kitEntry=Get-Content docs/evidence/pairstep/v04/result.json -Raw|ConvertFrom-Json -AsHashtable
$parentKit="$homeDir\docs\evidence\pairstep\v04\CCL-PairStep-1.zip"
function Connect-Shutter($b){
    $r=Get-Content "$repo\$b\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $script:root="$homeDir\target\shutter\$b"
    Confirm-Condition $r.ok 'build'
    foreach($k in 'guard','choose'){
        Confirm-Condition ((Get-Identity "$root\$k\linked.exe") -ceq $r.images[$k]) 'image'
    }
    $log.images=$r.images
}
function Set-Fixture($d,$who,$allow){
    $f=$parentRun.calls["$who-live"]
    $ticket=[byte[]](79,1,41,7)
    $id=$utf8.GetBytes($f.stdin)
    New-Folder $d
    [IO.File]::WriteAllBytes("$d\permit",[byte[]]($ticket+[byte]$allow+$id))
    [IO.File]::WriteAllBytes("$d\tape",[byte[]]($ticket+$id+$utf8.GetBytes($f.stdout)))
    foreach($p in $parentRun.states.normal.Keys){Copy-Input "$root\parent\lab" $d $p}
}
function Send-Chain($name,$d){
    $log.states[$name]=Get-Inventory $d
    $data=$utf8.GetBytes("790`n")
    $i=0
    foreach($role in 'guard','choose','guard','choose'){
        Check-Limit
        $data=Invoke-Native "$root\$role\linked.exe" $d "$name-$i" $data text @(0)
        $i++
    }
    Check-Set (Get-Inventory $d) $log.states[$name] 'stationary'
}
