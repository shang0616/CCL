# External testing only. There is no process manager in the application.
. "$PSScriptRoot\..\station\support.ps1"
$repo="$homeDir\docs\evidence\pulse"
$cap=Get-Content experiments/pulse/contract.json -Raw|ConvertFrom-Json -AsHashtable
$prior=Get-Content docs/evidence/station/v05/result.json -Raw|ConvertFrom-Json -AsHashtable
$parent="$homeDir\docs\evidence\station\v05\CCL-Station-1.zip"

function Open-Pulse($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\pulse\$name"
    $script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{}}
    foreach($f in Get-ChildItem pulse/*,experiments/pulse/* -File){$log.inputs[$f.Name]=Get-Identity $f.FullName}
}
function Stop-Pulse($errorInfo){
    $log.failure=$errorInfo.Exception.Message;$log.where=$errorInfo.ScriptStackTrace
    foreach($f in Get-ChildItem pulse/*,experiments/pulse/* -File){Copy-Input $f.DirectoryName "$ev/source" $f.Name}
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\pulse",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}
function Run-Image($tag,$exe,$dir,$request='',$exitCode=0,$answer=$null){
    Check-Limit
    $b=Invoke-Native $exe $dir $tag $utf8.GetBytes($request) text @($exitCode)
    if($null -ne $answer){Confirm-Condition ($log.calls[$tag].stdout -ceq $answer) "$tag output $($log.calls[$tag].stdout)"}
}
function Check-Set($a,$b,$title){
    Confirm-Condition ($a.Count -eq $b.Count) "$title length"
    foreach($key in $a.Keys){Confirm-Condition ($a[$key] -ceq $b[$key]) "$title $key"}
}
function New-Lab($name){
    $folder="$out\$name"
    foreach($k in 'w','p'){Copy-Input "$root\demo" $folder "$k/000"}
    return $folder
}
function New-Projects($src,$dest){
    foreach($kind in 'live','watch'){
        $ids=@(7,8,10,11,13,14)
        if($kind -eq 'watch'){$ids[2]=9}
        for($i=0;$i -lt 6;$i++){Copy-Input $src "$dest\$kind" ('{0:d3}' -f $ids[$i]) ([string][char](97+$i))}
        Copy-Input pulse "$dest\$kind" events.cclng g
        Copy-Input pulse "$dest\$kind" loop.cclng h
        $plan=[IO.File]::ReadAllText("$homeDir\pulse\live.plan").Replace("`r",'').TrimEnd()+"`n"
        if($kind -eq 'watch'){$plan=$plan.Replace('m w','r w')}
        [IO.File]::WriteAllText("$dest\$kind\plan",$plan)
    }
}
function Build-Pulse{
    $script:root="$out\station"
    Confirm-Condition ((Get-Identity $parent) -eq '589f028c22b817a698da149dbb40060dc6b446500210c7024649ccee48468fa3') 'parent'
    [IO.Compression.ZipFile]::ExtractToDirectory($parent,$root)
    Run-Image build "$root\station.exe" $root "1`n" 0 $sequence
    Run-Image verify "$root\station.exe" $root "0`n" 0 $sequence
    $log.station=Get-Products "$root\bin"
    Check-Set $log.station $prior.first 'trusted generation'
    Run-Image export "$root\station.exe" $root "2`n" 0 ((13..40|ForEach-Object{"$_`n"}) -join '')
    Test-Capsule "$root\source" "$root\src"
    New-Projects "$root\src" $out
    $script:cc="$root\bin\ccl.exe"
    $script:live="$out\live\linked.exe"
    $script:watcher="$out\watch\linked.exe"
    foreach($kind in 'live','watch'){
        Run-Image $kind $cc "$out\$kind"
        $log[$kind]=Get-Identity "$out\$kind\linked.exe"
        $log[$kind+'Imports']=@(Read-Imports "$out\$kind\linked.exe")
        Confirm-Condition (($log[$kind+'Imports'] -join ',') -ceq ((@($apiNames|ForEach-Object{"KERNEL32.dll/$_"})+'bcrypt.dll/BCryptGenRandom') -join ',')) 'imports'
    }
}
$one='9 1 1 4 1 2 3 4 5 17'
$two='21 2 2 4 -1 0 1 -1 0 0'
$three='4 3 1 0 6 5 4 3 2 1'
$first="$one 1 1 2 3 4 5 17"
$second="$one 2 17 2 3 4 5 1"
$other="$two 1 1 0 1 0 0 0"
$extra="$two 2 -1 0 1 -1 0 0"
$start="1 $one`n1 $two`n"
$bag="$extra $second $other $first"
$flow=$start+"5 8 $bag`n"
$repair="3 5 9 1 2`n0 9 1`n4 6 9 1 2`n0 21 2`n"
