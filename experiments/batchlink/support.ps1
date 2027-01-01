# External harness, no decisions. Only the two closed fixtures are admitted.
. "$PSScriptRoot\..\firstcut\support.ps1"
$repo="$homeDir\docs\evidence\batchlink"
$cap=Get-Content experiments/batchlink/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-BatchLink($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\batchlink\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{};priorCalls=$used}
    foreach($f in Get-ChildItem batchlink/*,experiments/batchlink/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\batchlink",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}

function Connect-Actors($build){
    Confirm-Condition ($build -cmatch '^b[0-9]{2}$') 'build name'
    $built=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $built.ok 'build'
    $script:actors=@{}
    foreach($kind in 'draft','check'){
        $actors[$kind]="$homeDir\target\batchlink\$build\$kind\linked.exe"
        $log.images[$kind]=Get-Identity $actors[$kind]
        Confirm-Condition ($built.images[$kind] -ceq $log.images[$kind]) 'actor'
    }
}
function Invoke-Actor($kind,$key,$dir,$epoch,$expected=$null){
    $opcode=if($kind -eq 'draft'){750}else{751}
    $log.states[$key]=Get-Inventory $dir
    Run-Image $key $actors[$kind] $dir "$opcode`n$epoch`n" 0 $expected
    $after=Get-Inventory $dir
    if($kind -eq 'draft' -and !$log.states[$key].Contains('bundle') -and $after.Contains('bundle')){
        $log.states["$key-after"]=$after
        $after=@{}+$after
        $after.Remove('bundle')
    }
    Check-Set $after $log.states[$key] 'changed'
}
function Get-Templates{
    $index=Get-Content docs/evidence/rebind/v05/result.json -Raw|ConvertFrom-Json -AsHashtable
    $archive="$homeDir\docs\evidence\rebind\v05\CCL-Rebind-1.zip"
    Confirm-Condition ((Get-Identity $archive) -ceq $index.zip) 'parent'
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,"$out\prior")
    Check-Set (Get-Inventory "$out\prior") $index.files 'parent bytes'
}
