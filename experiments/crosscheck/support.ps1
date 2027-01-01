# External tooling only. Launch static images, relay bytes or inspect snapshots.
. "$PSScriptRoot\..\footprint\support.ps1"
$repo="$homeDir\docs\evidence\crosscheck"
$cap=Get-Content experiments/crosscheck/contract.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Crosscheck($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\crosscheck\$name";$script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'fresh only'
    # Direct counts launches by this driver. Crosscheck also charges every
    # prior batch, including cold runs and failed batches, against its original cap.
    $script:priorCalls=0
    $script:spent=0;$script:used=0;$script:builds=0
    New-Folder $ev;New-Folder $out
    foreach($item in Get-ChildItem "$repo\*\result.json"){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms;$script:priorCalls+=$r.calls.Count
    }
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';ok=$false;calls=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};states=[ordered]@{}}
    $log.priorCalls=$priorCalls
    foreach($f in Get-ChildItem crosscheck/*,experiments/crosscheck/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$ev/source" $f.Name
    }
}
function Check-Limit{
    Confirm-Condition ($priorCalls+$used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls or time'
    foreach($entry in @(@("$homeDir\target\crosscheck",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -Recurse -File|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}

$design=Get-Content experiments/crosscheck/cases.json -Raw|ConvertFrom-Json -AsHashtable
function Read-History($name){
    $def=$design.histories[$name]
    $w=$worlds[$def.base]
    $table=@{}
    foreach($k in 0..7){$table[$k]=[byte[]]@(0,16)}
    for($i=0;$i -lt $w.path.Count;$i++){
        $next=if($i+1 -eq $w.path.Count){16}else{$w.path[$i+1]}
        $table[[int]$w.path[$i]]=[byte[]]@($w.sign[$i],$next)
    }
    foreach($entry in $def.change){$table[[int]$entry[0]]=[byte[]]@($entry[1],$entry[2])}
    return $table
}
function Write-Scenario($d,$name,$m,$policy=-1,$spec=$null){
    $w=$worlds[$design.histories[$name].base]
    $p=@(82,1,11,$w.path[0],$w.lane,$m)
    New-Folder $d
    if($policy -lt 0){
        $rows=Read-History $name
        New-Folder "$d\old"
        foreach($i in 0..7){
            $v=[byte[]]@(0,16,0,16)
            $v[2*$w.lane]=$rows[$i][0]
            $v[2*$w.lane+1]=$rows[$i][1]
            [IO.File]::WriteAllBytes(("$d\old\{0:d3}" -f $i),$v)
        }
    }elseif(!$spec){
        $p+=@(0,3,0,0,0,0)
    }else{
        $p+=@($spec[2],$policy)+$spec[3]+@([int]($spec[5] -ne '-'))
        foreach($j in 0..3){
            $src=if($j -eq 3){$spec[5]}else{$spec[4][$j]}
            if($src -eq '-'){continue}
            $origin=if($src -eq 'wrong'){'tail'}elseif($src -in 'partial','live','new'){'short'}else{$src}
            $rows=Read-History $origin
            if($src -eq 'wrong'){$rows[7]=[byte[]]@(0,16)}
            $epoch=if($src -in 'new','live'){12}else{11}
            $area=if($j -eq 3){'origin'}else{'late'}
            New-Folder "$d\$area"
            foreach($i in 0..7){
                if($src -eq 'partial' -and $i -eq 7){continue}
                $id=if($j -eq 3){$i}else{8*$j+$i}
                $v=[byte[]]@($epoch,$w.lane,$i,$rows[$i][0],$rows[$i][1])
                [IO.File]::WriteAllBytes(("$d\$area\{0:d3}" -f $id),$v)
            }
        }
    }
    [IO.File]::WriteAllBytes("$d\permit",[byte[]]$p)
}
function Get-Actor($build,$kind){
    $r=Get-Content "$repo\$build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'compile'
    $log.images=$r.images
    Copy-Input "$homeDir\target\crosscheck\$build\$kind" "$out\$kind" linked.exe
    $script:actor="$out\$kind\linked.exe"
    Confirm-Condition ((Get-Identity $actor) -ceq $r.images[$kind]) 'image'
}
function Invoke-Case($key,$d,$q,$capture=$false){
    $before=Get-Inventory $d
    $log.states[$key]=$before
    Run-Image $key $actor $d $q
    $target=@{}+$before
    if($capture){
        $v=[IO.File]::ReadAllBytes("$d\memo")
        $target.memo=Get-Identity "$d\memo"
        $log.memos[$key]=[Convert]::ToHexString($v)
        Confirm-Condition ($log.calls[$key].stdout -ceq "731`n$($v.Length)`n") 'write'
    }
    Check-Set (Get-Inventory $d) $target $key
    $log.calls[$key].verified=$true
}
