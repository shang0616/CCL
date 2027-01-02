# External harness, no decisions. The corpus and checker are separate closed builds.
. "$PSScriptRoot\..\firstcut\support.ps1"
$repo="$homeDir\docs\evidence\fetch"
$cap=Get-Content experiments/fetch/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Fetch($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\fetch\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.PSBase.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{};priorCalls=$used}
    foreach($f in Get-ChildItem fetch/*,experiments/fetch/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\fetch",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}

$roles='client','worker','review'
function Get-Actors($name){
    $r=Get-Content "$repo\$name\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'build'
    $script:root="$homeDir\target\fetch\$name"
    foreach($k in $roles){
        Confirm-Condition ((Get-Identity "$root\$k\linked.exe") -ceq $r.images[$k]) 'non-stationary build'
    }
    $log.images=$r.images
    $log.owner=$name
}

function Save-Frame($d,$name){
    $snap=Get-Inventory $d
    $log.states[$name]=$snap
    foreach($item in $snap.Keys){
        $dst="$out\records\$($snap[$item])"
        if(!(Test-Path -LiteralPath $dst)){Copy-Input $d "$out\records" $item $snap[$item]}
    }
}

$tasks=Get-Content experiments/fetch/tasks.json -Raw|ConvertFrom-Json -AsHashtable
function New-Input($d,$t,$mode){
    New-Folder "$d\book"
    New-Folder "$d\bill"
    New-Folder "$d\source"
    $epoch=$t.program[0]
    [IO.File]::WriteAllText("$d\program",($t.program -join ' ')+"`n")
    [IO.File]::WriteAllText("$d\permit","$epoch $($t.program[3]) $($t.last)`n")
    [IO.File]::WriteAllText("$d\policy","$epoch $mode $($t.cap) $($t.mask)`n")
    foreach($s in $t.sources){
        $f="$d\source\"+('{0:d3}' -f $s[0])
        [IO.File]::WriteAllText($f,"$epoch "+($s -join ' ')+"`n")
    }
}
function Get-Lines($t,[int]$lo=1,[int]$hi=32){
    $text=''
    for($i=$lo;$i -le [Math]::Min($t.events.Count,$hi);$i++){
        $text+=(@($t.program[0],$i)+@($t.events[$i-1]) -join ' ')+"`n"
    }
    return $text
}
function Inspect-Log($name,$d,$wire,$good=$true){
    $before=Get-Inventory $d
    Run-Image $name "$root\review\linked.exe" $d $wire
    Save-Frame $d $name
    Check-Set $log.states[$name] $before 'read only'
    $value=$log.calls[$name].stdout
    if($good){Confirm-Condition ($value -cmatch '^\d+ 9 \d+\n$') $name}
    else{Confirm-Condition ($value -ceq "0 8`n") $name}
}
