# External harness, no decisions. The corpus and checker are separate closed builds.
. "$PSScriptRoot\..\firstcut\support.ps1"
$repo="$homeDir\docs\evidence\pivot"
$cap=Get-Content experiments/pivot/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Pivot($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\pivot\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.PSBase.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{};priorCalls=$used}
    foreach($f in Get-ChildItem pivot/*,experiments/pivot/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\pivot",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}

$roles='pivot','full','need','review'
function Get-Actors($name){
    $r=Get-Content "$repo\$name\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'build'
    $script:root="$homeDir\target\pivot\$name"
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

$tasks=Get-Content experiments/pivot/tasks.json -Raw|ConvertFrom-Json -AsHashtable
function New-Input($dest,$t){
    New-Folder "$dest\book"
    foreach($file in 'program','permit'){
        [IO.File]::WriteAllText("$dest\$file",($t[$file] -join ' ')+"`n")
    }
}
function Get-Lines($t,[int]$lo=1,[int]$hi=64){
    $text=''
    for($i=$lo;$i -le [Math]::Min($t.inputs.Count,$hi);$i++){
        foreach($wrong in $t.before["$i"]){$text+=$wrong+"`n"}
        $text+=(@($t.program[0],$i)+@($t.inputs[$i-1]) -join ' ')+"`n"
    }
    return $text
}
function Run-Flow($tag,$role,$dir,$request,$expect=$null){
    Run-Image $tag "$root\$role\linked.exe" $dir $request
    Save-Frame $dir $tag
    if($null -ne $expect){Confirm-Condition ($log.calls[$tag].stdout -ceq $expect) "wire $tag"}
}
