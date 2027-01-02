# Follow-up only, prior and counter measurements stay separate.
param([Parameter(Mandatory)][ValidatePattern('^v[0-9]{2}$')][string]$Run,[string]$Build='v02')
. "$PSScriptRoot\..\tally\support.ps1"
$repo="$homeDir\docs\evidence\prism"
$cap=Get-Content experiments/prism/contract.json -Raw|ConvertFrom-Json -AsHashtable
$out="$homeDir\target\prism\$Run"
$ev="$repo\$Run"
Confirm-Condition ($Build -cmatch '^v[0-9]{2}$' -and !(Test-Path $out) -and !(Test-Path $ev)) fresh
$exe="$homeDir\target\prism\$Build\test\linked.exe"
$owner=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json
Confirm-Condition ($owner.ok -and $owner.image -ceq (Get-Identity $exe)) image
$spent=0;$used=1;$builds=0
foreach($item in Get-ChildItem "$repo\*\result.json"){
    $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
    $spent+=$r.wall_ms;$used+=$r.calls.Count
}
Confirm-Condition (((Get-ChildItem target/prism -File -Recurse|Measure-Object Length -Sum).Sum) -lt $cap.limits.scratch_mib*1MB) scratch
New-Folder $ev;New-Folder $out
$log=[ordered]@{run=$Run;os=[Environment]::OSVersion.VersionString;path='';prior=$used;ok=$false;inputs=[ordered]@{};calls=[ordered]@{};image=$owner.image;build=$Build}
try{
    foreach($f in Get-ChildItem experiments/prism/counter.*,experiments/prism/world.py -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
        Copy-Input $f.DirectoryName $out $f.Name
    }
    foreach($s in 271,443,601,829,997){
        foreach($a in 'E','F'){
            $tag="$a$s"
            Run-Image $tag $exe $out ([IO.File]::ReadAllText("$homeDir\target\prism-streams\$tag.txt"))
            Confirm-Condition ($log.calls[$tag].stdout.Split("`n").Length -eq 49) $tag
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
