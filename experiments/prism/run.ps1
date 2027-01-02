# External launcher only. Generate sensor streams separately, from repo root.
param([Parameter(Mandatory)][ValidatePattern('^v[0-9]{2}$')][string]$Run)
. "$PSScriptRoot\..\tally\support.ps1"
$repo="$homeDir\docs\evidence\prism"
$cap=Get-Content experiments/prism/contract.json -Raw|ConvertFrom-Json -AsHashtable
$out="$homeDir\target\prism\$Run"
$ev="$repo\$Run"
Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) fresh
New-Folder $ev;New-Folder $out
$spent=0;$used=1; # v01 range closed the pipe early, no exit receipt. Count its launch.$builds=0
foreach($item in Get-ChildItem "$repo\*\result.json"){
    $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
    $spent+=$r.wall_ms;$used+=$r.calls.Count
}
$log=[ordered]@{run=$Run;os=[Environment]::OSVersion.VersionString;path='';prior=$used;ok=$false;inputs=[ordered]@{};calls=[ordered]@{}}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls/time'
    foreach($entry in @(@("$homeDir\target\prism",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        $sum=(Get-ChildItem $entry[0] -File -Recurse|Measure-Object Length -Sum).Sum
        Confirm-Condition ($sum -lt $entry[1]*1MB) 'bytes'
    }
}
try{
    foreach($f in Get-ChildItem prism/*,experiments/prism/*,pulse/events.cclng,duet/end.cclng -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName "$out\inputs" $f.Name
    }
    Start-Lab
    $d="$out\test"
    Copy-Input $seed $d source
    Copy-Input prism $d probe.plan recipe
    $parts='pulse/events','prism/probe','duet/end'
    for($i=0;$i -lt 3;$i++){Copy-Input $homeDir $d "$($parts[$i]).cclng" ('add/{0:d3}' -f $i)}
    Run-Image make $prep $d "1`n28`n29`n30`n"
    Run-Image check $prep $d "0`n28`n29`n30`n" 0 $log.calls.make.stdout
    Run-Image compile $cc $d
    $exe="$d\linked.exe"
    $log.image=Get-Identity $exe
    $log.imports=@(Read-Imports $exe)
    $src="$homeDir\target\prism-streams"
    $one=[IO.File]::ReadAllText("$src\A271.txt")
    $prefix=($one.Split("`n")[0..24] -join "`n")+"`n"
    Run-Image range $exe $d ('31'+$prefix.Substring($prefix.IndexOf(' '))) 0 "0 8`n"
    Run-Image short $exe $d $prefix
    Run-Image badkey $exe $d ($prefix+"2`n") 0 $log.calls.short.stdout
    foreach($s in 271,443,601,829,997){
        foreach($a in 'A','B','C','D','S','T'){
            $tag="$a$s"
            Run-Image $tag $exe $d ([IO.File]::ReadAllText("$src\$tag.txt"))
            Confirm-Condition ($log.calls[$tag].stdout.Split("`n").Length -eq 49) $tag
        }
    }
    foreach($tag in 'swap','invert'){Run-Image $tag $exe $d ([IO.File]::ReadAllText("$src\$tag.txt"))}
    Run-Image extra $exe $d ($one+"0`n") 0 ($log.calls.A271.stdout+"0 8`n")
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{
    if(!$log.ok){[IO.Compression.ZipFile]::CreateFromDirectory("$out\inputs","$ev\inputs.zip")}
    Close-Run
}
