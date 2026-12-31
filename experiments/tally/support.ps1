# Only launch, route the unmodified wire, supply synthetic fixtures and take measurements.
. "$PSScriptRoot\..\pulse\support.ps1"
$repo="$homeDir\docs\evidence\tally"
$cap=Get-Content experiments/tally/contract.json -Raw|ConvertFrom-Json -AsHashtable
$base=Get-Content docs/evidence/pulse/v06/result.json -Raw|ConvertFrom-Json -AsHashtable
$kit="$homeDir\docs\evidence\pulse\v06\CCL-Pulse-1.zip"
function Open-Tally($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\tally\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    foreach($f in Get-ChildItem tally/*,experiments/tally/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\tally",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}
function New-World($name){
    $dir="$out\$name"
    foreach($kind in 'w','ask','bill','end','sample'){New-Folder "$dir\$kind"}
    Copy-Input "$seed\work" $dir w/000
    return $dir
}
function Set-Reading($dir,$q,$offer){
    $file=Join-Path $dir ('sample/{0:d3}' -f ($q-1))
    Confirm-Condition (!(Test-Path $file)) 'new fixture'
    [IO.File]::WriteAllText($file,$offer+"`n")
}
function Remember-World($tag,$dir){
    $log.states[$tag]=Get-Inventory $dir
}
function Start-Lab{
    Confirm-Condition ((Get-Identity $kit) -ceq $base.zip) 'trusted archive'
    $script:seed="$out\seed"
    [IO.Compression.ZipFile]::ExtractToDirectory($kit,$seed)
    Run-Image build "$seed\station.exe" $seed "1`n" 0 $sequence
    Run-Image verify "$seed\station.exe" $seed "0`n" 0 $sequence
    Check-Set (Get-Products "$seed\bin") $base.station 'station'
    $script:cc="$seed\bin\ccl.exe"
    Run-Image prep $cc "$seed\prep"
    $script:prep="$seed\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'prep'
}
function Write-Project($kind,$dir){
    Copy-Input $seed $dir source
    if($kind -eq 'meter'){
        $ids=@(7,8,11,28,29,30,31)
        $extra=@('tally/offset.cclng','pulse/events.cclng','tally/main.cclng','tally/meter.cclng')
        Copy-Input tally $dir meter.plan recipe
    }else{
        $ids=@(7,8,10,11,13,28,29,30,31)
        $extra=@('tally/offset.cclng','pulse/events.cclng','pulse/loop.cclng','tally/main.cclng')
        $plan=[IO.File]::ReadAllText("$homeDir\tally\live.plan")
        if($kind -eq 'view'){$ids[2]=9;$plan=$plan.Replace('m w','r w').Replace("`nw ","`nr ")}
        [IO.File]::WriteAllText("$dir\recipe",$plan)
    }
    for($i=0;$i -lt $extra.Count;$i++){Copy-Input $homeDir $dir $extra[$i] ('add/{0:d3}' -f $i)}
    $sel=($ids|ForEach-Object{"$_`n"}) -join ''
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
    if($kind -in 'live','view','meter'){$expected+='bcrypt.dll/BCryptGenRandom'}
    Confirm-Condition ((@(Read-Imports $exe) -join ',') -ceq ($expected -join ',')) "$kind imports"
}
function Build-Lab{
    Start-Lab
    foreach($kind in 'live','meter','view'){
        Write-Project $kind "$out\$kind"
        Compile-Lab $kind "$out\$kind"
    }
}
function Call-Lab($tag,$kind,$dir,$request,$exitCode=0,$reply=$null){
    $exe="$out\$kind\linked.exe"
    Confirm-Condition ((Get-Identity $exe) -ceq $log.images[$kind]) "image $kind"
    Run-Image $tag $exe $dir $request $exitCode $reply
    $log.calls[$tag].role=$kind
    Remember-World $tag $dir
}
function Command-Key($line,$op){
    $f=$line.Trim().Split(' ')
    Confirm-Condition ($f.Count -eq 14 -and $f[0] -ceq '61') "request $line"
    return "$op "+($f[1,3,4,5,6,7,8,9,10] -join ' ')+"`n"
}
function Save-Slots($dir,$name){
    $saved=[ordered]@{}
    foreach($key in (Get-Inventory $dir).Keys){$saved[$key]=[Convert]::ToHexString([IO.File]::ReadAllBytes("$dir\$key"))}
    $log[$name]=$saved
}
