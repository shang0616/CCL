# External tooling only. Launch static images, relay bytes or inspect snapshots.
. "$PSScriptRoot\..\firstcut\support.ps1"
$repo="$homeDir\docs\evidence\footprint"
$cap=Get-Content experiments/footprint/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Footprint($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\footprint\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:used+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    foreach($f in Get-ChildItem footprint/*,experiments/footprint/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\footprint",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}

$worlds=Get-Content experiments/footprint/worlds.json -Raw|ConvertFrom-Json -AsHashtable
function Use-Images($build){
    $r=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'compiled'
    foreach($role in 'capture','review'){
        Copy-Input "$homeDir\target\footprint\$build\$role" "$out\$role" linked.exe
        $log.images[$role]=Get-Identity "$out\$role\linked.exe"
        Confirm-Condition ($log.images[$role] -ceq $r.images[$role]) 'image'
    }
}
function Write-Sample($d,$w,[int]$m,[int]$role,[int]$limit=0){
    $lane=$w.lane
    $root=$w.path[0]
    $area=if($role -eq 1){'old'}else{'now'}
    New-Folder "$d\$area"
    [IO.File]::WriteAllBytes("$d\permit",[byte[]]@(81,1,11,$root,$lane,$m,$limit,$role))
    $p=2*$lane
    foreach($k in 0..7){
        $v=[byte[]]@(0,16,0,16)
        $j=-1
        # JSON integers may be Int64. Locate the row by numeric equality.
        for($i=0;$i -lt $w.path.Count;$i++){
            if($w.path[$i] -eq $k){$j=$i}
        }
        if($j -ge 0){
            $v[$p]=$w.sign[$j]
            if($j+1 -lt $w.path.Count){$v[$p+1]=$w.path[$j+1]}
        }
        foreach($entry in $w.off){
            if($entry[0] -eq $k){$v[$p]=$entry[1];$v[$p+1]=$entry[2]}
        }
        if($role -eq 1 -and $w.other -and $k -eq $root){$v[2-$p]=$w.other}
        if($role -eq 2){
            foreach($entry in $w.edits){
                if($entry[0] -eq $k){$v[$p]=$entry[1];$v[$p+1]=$entry[2]}
            }
        }
        [IO.File]::WriteAllBytes(("$d\$area\{0:d3}" -f $k),$v)
    }
}
function Invoke-Row($key,$role,$d,$query){
    Remember-World "$key-in" $d
    Run-Image $key "$out\$role\linked.exe" $d $query
    Remember-World "$key-out" $d
    $hashes=@{}+$log.states["$key-in"]
    if($role -eq 'capture'){
        $raw=[IO.File]::ReadAllBytes("$d\record")
        $log.records[$key]=[Convert]::ToHexString($raw)
        $hashes.record=Get-Identity "$d\record"
        Confirm-Condition ($log.calls[$key].stdout -ceq "721`n$($raw.Length)`n") 'capture'
    }
    Check-Set $log.states["$key-out"] $hashes $key
}
