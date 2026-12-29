# External observation only. None of these scripts enter the unpacked source kit.
. "$PSScriptRoot\..\suite\support.ps1"
$policy=Get-Content experiments/root/contract.json -Raw|ConvertFrom-Json
$baseline=Get-Content docs/evidence/suite/b02/result.json -Raw|ConvertFrom-Json -AsHashtable
function Open-Root($name,$planned){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'run ID'
    $script:out="$homeDir\target\root\$name"
    $script:ev="$homeDir\docs\evidence\root\$name"
    Confirm-Condition (!(Test-Path -LiteralPath $out) -and !(Test-Path -LiteralPath $ev)) 'use clean batch'
    $script:used=0;$script:spent=0;$script:builds=0
    foreach($old in Get-ChildItem docs/evidence/root/*/result.json -ErrorAction SilentlyContinue){
        $r=Get-Content -Raw -LiteralPath $old.FullName|ConvertFrom-Json -AsHashtable
        $script:used+=$r.calls.Count
        $script:spent+=$r.wall_ms
    }
    Confirm-Condition ($used+$planned -le $policy.limits.runs -and $spent -lt 150000) 'budget'
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';calls=[ordered]@{};ok=$false}
    New-Folder $out;New-Folder $ev
    foreach($f in Get-ChildItem experiments/root/*,root/* -File){Copy-Input $f.DirectoryName "$ev/source" $f.Name}
}
function Read-Slots($exe,[bool]$isLift){
    $b=[IO.File]::ReadAllBytes($exe)
    $expect=@('forge\compiler.cclng','native\port.cclng','native\make.cclng','turn\stream.cclng','suite\target.cclng','suite\build.cclng','root\emit.cclng','root\base.cclng','root\lift.cclng','base.exe')+@('')*6
    if($isLift){$expect+='start.exe'}else{$expect+=@('mirror.exe','lift.exe')}
    $expect+=@('')*(32-$expect.Count)
    for($i=0;$i -lt 32;$i++){
        $pos=$b.Length-2048+64*$i
        $value=[Text.Encoding]::ASCII.GetString($b,$pos,64)
        Confirm-Condition ($value -ceq $expect[$i].PadRight(64,[char]0)) "filename slot $i"
    }
    return Test-Image $exe $true
}
function Invoke-Step($dir,$label,$file,$allowed=@(0)){
    Confirm-Condition ($used -lt $policy.limits.runs -and $spent+$timer.ElapsedMilliseconds -lt 164000) 'before run'
    $null=Invoke-Native "$dir\$file" $dir $label @() text $allowed
    Confirm-Condition (!$log.calls[$label].size) "unexpected output $label"
}
