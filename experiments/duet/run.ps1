# External measurements. No host policy. Source files are only in the worker's plan.
param([Parameter(Mandatory)][string]$Run,[string]$Build='b01',[ValidateSet('build','test','public','controls')][string]$Kind='build')
. "$PSScriptRoot\..\tally\support.ps1"
. "$PSScriptRoot\..\fetch\relay.ps1"
$repo="$homeDir\docs\evidence\duet"
$cap=Get-Content experiments/duet/contract.json -Raw|ConvertFrom-Json -AsHashtable
$dataset=Get-Content experiments/duet/inputs.json -Raw|ConvertFrom-Json -AsHashtable
Confirm-Condition ($Run -cmatch '^[bv][0-9]{2}$' -and $Build -cmatch '^b[0-9]{2}$') name
$out="$homeDir\target\duet\$Run"
$ev="$repo\$Run"
Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) fresh
New-Folder $ev;New-Folder $out
$spent=0;$used=0;$builds=0
foreach($item in Get-ChildItem "$repo\*\result.json"){
    $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
    $spent+=$r.wall_ms;$used+=$r.calls.Count
}
$log=[ordered]@{run=$Run;kind=$Kind;os=[Environment]::OSVersion.VersionString;path='';prior=$used;ok=$false;inputs=[ordered]@{};images=[ordered]@{};calls=[ordered]@{};states=[ordered]@{}}
foreach($f in Get-ChildItem duet/*,experiments/duet/* -File){
    $log.inputs[$f.Name]=Get-Identity $f.FullName
    Copy-Input $f.DirectoryName "$out\inputs" $f.Name
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls/time'
    foreach($entry in @(@("$homeDir\target\duet",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        [long]$total=0
        foreach($p in [IO.Directory]::EnumerateFiles($entry[0],'*','AllDirectories')){$total+=([IO.FileInfo]$p).Length}
        Confirm-Condition ($total -lt $entry[1]*1MB) 'bytes'
    }
}
function Save-Frame($d,$name){
    $frame=[ordered]@{}
    foreach($folder in 'source','bill','book'){
        $frame[$folder]=@(foreach($p in [IO.Directory]::GetFiles("$d\$folder") | Sort-Object){
            ([IO.Path]::GetFileName($p))+':'+[Convert]::ToHexString([IO.File]::ReadAllBytes($p))
        })
    }
    $log.states[$name]=$frame
}
function Start-Case($name,$w,$m,$cuts){
    $d="$out\$name"
    foreach($f in 'source','bill','book'){New-Folder "$d\$f"}
    $rows=$dataset.worlds[$w]
    foreach($r in $rows){[IO.File]::WriteAllBytes(("$d\source\{0:d3}" -f ($r[0]-1)),[byte[]]$r)}
    $n=0
    foreach($cut in $cuts){
        $data="$m`n"
        while($n -lt $cut){$data+=($rows[$n][0..10] -join ' ')+"`n";$n++}
        Invoke-Pair "$name-$n" $d $data
    }
}
try{
    if($Kind -eq 'build'){
        Start-Lab
        foreach($role in 'client','worker'){
            $d="$out\$role"
            Copy-Input $seed $d source
            Copy-Input duet $d "$role.plan" recipe
            $parts=@('pulse/events','pivot/program','pivot/loop')
            if($role -eq 'client'){$parts+='duet/learn'}
            $parts+="duet/$role";$parts+='duet/end'
            $seq=''
            for($i=0;$i -lt $parts.Count;$i++){
                Copy-Input $homeDir $d "$($parts[$i]).cclng" ('add/{0:d3}' -f $i)
                $seq+="$($i+28)`n"
            }
            Run-Image "$role-make" $prep $d ("1`n"+$seq)
            Run-Image "$role-check" $prep $d ("0`n"+$seq) 0 $log.calls["$role-make"].stdout
            Run-Image "$role-build" $cc $d
            $log.images[$role]=Get-Identity "$d\linked.exe"
        }
    }else{
        $root="$homeDir\target\duet\$Build"
        $r=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
        Confirm-Condition $r.ok built
        Check-Set $log.inputs $r.inputs versions
        $log.images=$r.images;$log.owner=$Build
        foreach($k in $r.images.Keys){Confirm-Condition ((Get-Identity "$root\$k\linked.exe") -ceq $r.images[$k]) $k}
        if($Kind -eq 'test'){
            Start-Case smoke limits 4 @(18,43,48)
        }
        if($Kind -eq 'public'){
            foreach($w in 0..5){foreach($m in 0..6){Start-Case "w$w-$m" "w$w" $m @(48)}}
        }
        if($Kind -eq 'controls'){
            Start-Case split w0 4 @(18,43,48)
            Start-Case blank blank 4 @(48)
            Start-Case change changed 4 @(48)
            $d="$out\split"
            Run-Image wrong "$root\client\linked.exe" $d "3`n" 0 "0 8`n"
            $v=$dataset.worlds.limits[42][0..10] -join ' '
            foreach($f in 'source','bill','book'){New-Folder "$out\gate\$f"}
            [IO.File]::WriteAllBytes("$out\gate\source\042",[byte[]]$dataset.worlds.limits[42])
            Run-Image denied "$root\worker\linked.exe" "$out\gate" "$v 1`n" 0 "0 8`n"
            Save-Frame "$out\gate" denied
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{
    if(!$log.ok){[IO.Compression.ZipFile]::CreateFromDirectory("$out\inputs","$ev\inputs.zip")}
    Close-Run
}
