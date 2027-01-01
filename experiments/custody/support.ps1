# External harness, no decisions. Only the two closed fixtures are admitted.
. "$PSScriptRoot\..\firstcut\support.ps1"
$repo="$homeDir\docs\evidence\custody"
$cap=Get-Content experiments/custody/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Custody($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\custody\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{};priorCalls=$used}
    foreach($f in Get-ChildItem custody/*,experiments/custody/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\custody",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}


function Connect-Custody($build){
    Confirm-Condition ($build -cmatch '^b[0-9]{2}$') 'build name'
    $built=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $script:actor="$homeDir\target\custody\$build\gate\linked.exe"
    $log.images.gate=Get-Identity $actor
    Confirm-Condition ($built.ok -and $built.images.gate -ceq $log.images.gate) 'gate'
}
function Invoke-Gate($key,$dir,$epoch,$op=760){
    $log.states[$key]=Get-Inventory $dir
    Run-Image $key $actor $dir "$op`n$epoch`n"
    Check-Set (Get-Inventory $dir) $log.states[$key] 'read-only gate'
}
function Open-Materials{
    $a="$homeDir\docs\evidence\rebind\v05\CCL-Rebind-1.zip"
    $b="$homeDir\docs\evidence\batchlink\records.zip"
    Confirm-Condition ((Get-Identity $a) -ceq 'B019B959046FDAADFA3E73EBFCA74743D4B055DD56C33DF19C510C46661E3E21') 'approval'
    Confirm-Condition ((Get-Identity $b) -ceq 'A33A00F5CF2E8B1D7C329C991C395FD21F91A2C6B0E44F1FE8AE5E465AD90D53') 'archives'
    [IO.Compression.ZipFile]::ExtractToDirectory($a,"$out\owner")
    [IO.Compression.ZipFile]::ExtractToDirectory($b,"$out\archive")
    $script:parentSets=(Get-Content docs/evidence/batchlink/v03/result.json -Raw|ConvertFrom-Json -AsHashtable).states
    $script:attacks=(Get-Content docs/evidence/batchlink/v04/result.json -Raw|ConvertFrom-Json -AsHashtable).states
}
function New-Scope($dir,$family,$mode,$epoch){
    $key="$family-$mode"
    New-Folder "$dir\start"
    New-Folder "$dir\done"
    $limit=if($mode){4}else{24}
    $p=[byte[]](@(76,1,$epoch,$mode,1,$limit)+(@(1)*24))
    [IO.File]::WriteAllBytes("$dir\policy",$p)
    Copy-Input "$out\archive" $dir $parentSets[$key].bundle bundle
    foreach($i in 0..23){
        $slot='{0:d3}' -f $i
        Copy-Input "$out\owner\$family" $dir "units/$slot/a" "src/$slot"
        Copy-Input "$out\owner\$family" $dir "binary/item/$slot" "image/$slot"
    }
}
