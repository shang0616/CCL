# External tooling only. Launch static images, relay bytes or inspect snapshots.
. "$PSScriptRoot\..\stride\support.ps1"
$repo="$homeDir\docs\evidence\latch"
$cap=Get-Content experiments/latch/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Latch($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\latch\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
        if($r.Contains('shell')){$script:used+=$r.shell.native}
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    foreach($f in Get-ChildItem latch/*,experiments/latch/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\latch",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}


$target=Get-Content docs/evidence/tally/v06/result.json -Raw|ConvertFrom-Json -AsHashtable
$proof=Get-Content docs/evidence/proofpath/v08/result.json -Raw|ConvertFrom-Json -AsHashtable
function Write-Project($kind,$dir){
    Copy-Input $seed $dir source
    if($kind -eq 'restore'){
        $ids=7,11,28,29,30,30,31,32,33
        $extra='pulse/events','stride/offset','stride/main','proofpath/common','proofpath/recover','latch/flush'
        $text=[IO.File]::ReadAllText("$homeDir\proofpath\recover.plan").Replace('3 8','3 9').Replace('r gate 0',":- -`nr gate 0")
    }else{
        $ids=0,0,1,2,4,5,5,28
        $extra=@('latch/main')
        $text=[IO.File]::ReadAllText("$homeDir\latch\main.plan")
        if($kind -eq 'reader'){$text=$text.Replace('w built','r built')}
    }
    [IO.File]::WriteAllText("$dir\recipe",$text)
    for($i=0;$i -lt $extra.Count;$i++){Copy-Input $homeDir $dir "$($extra[$i]).cclng" ('add/{0:d3}' -f $i)}
    $sel=($ids|ForEach-Object{"$_`n"}) -join ''
    [IO.File]::WriteAllText("$dir\make.ints","1`n"+$sel)
    [IO.File]::WriteAllText("$dir\check.ints","0`n"+$sel)
}
function Compile-Role($kind,$dir){
    Run-Image "$kind-make" $prep $dir ([IO.File]::ReadAllText("$dir\make.ints"))
    Run-Image "$kind-check" $prep $dir ([IO.File]::ReadAllText("$dir\check.ints")) 0 $log.calls["$kind-make"].stdout
    Run-Image "$kind-build" $cc $dir
    $log.images[$kind]=Get-Identity "$dir\linked.exe"
    $imports=@($apiNames|ForEach-Object{"KERNEL32.dll/$_"})
    if($kind -eq 'restore'){$imports+='bcrypt.dll/BCryptGenRandom'}
    Confirm-Condition ((@(Read-Imports "$dir\linked.exe") -join ',') -ceq ($imports -join ',')) "imports $kind"
}
function Build-Stage{
    Start-Lab
    foreach($k in 'restore','issue','reader'){
        Write-Project $k "$out\$k"
        Compile-Role $k "$out\$k"
    }
}
function Use-Stage($build){
    $b=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $b.ok 'build'
    $script:seed="$homeDir\target\latch\$build\seed"
    foreach($k in 'restore','issue','reader'){
        Copy-Input "$homeDir\target\latch\$build\$k" "$out\$k" linked.exe
        $log.images[$k]=$b.images[$k]
        Confirm-Condition ((Get-Identity "$out\$k\linked.exe") -ceq $b.images[$k]) 'prior image'
    }
}
