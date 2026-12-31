# Outside the delivered programs. Child processes see only SystemRoot and an empty PATH.
. "$PSScriptRoot\..\suite\support.ps1"
$repo="$homeDir\docs\evidence\station"
$prev=Get-Content 'docs/evidence/bindkit/v05/result.json' -Raw|ConvertFrom-Json -AsHashtable
$units=Get-Content 'station/units.json' -Raw|ConvertFrom-Json
$cap=Get-Content 'experiments/station/contract.json' -Raw|ConvertFrom-Json -AsHashtable
function Open-Station($name){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'batch name'
    $script:out="$homeDir\target\station\$name"
    $script:ev="$repo\$name"
    Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'use a fresh batch'
    $script:used=0;$script:spent=0;$script:builds=0;$script:space=0
    foreach($item in Get-ChildItem "$repo\*\result.json" -ErrorAction SilentlyContinue){
        $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$r.wall_ms
        $script:used+=$r.calls.Count
        $script:space+=$r.scratch_bytes
    }
    Confirm-Condition ($space -lt $cap.limits.scratch_mib*1MB) 'scratch cap'
    New-Folder $out;New-Folder $ev
    $script:log=[ordered]@{run=$name;path='';os=[Environment]::OSVersion.VersionString;calls=[ordered]@{};ok=$false;inputs=[ordered]@{}}
    foreach($f in Get-ChildItem station/*,experiments/station/* -File){
        $log.inputs[$f.Name]=Get-Identity $f.FullName
    }
}
function Stop-Station($errorInfo){
    $log.failure=$errorInfo.Exception.Message
    $log.where=$errorInfo.ScriptStackTrace
    foreach($f in Get-ChildItem station/*,experiments/station/* -File){ Copy-Input $f.DirectoryName "$ev/source" $f.Name }
}
function Invoke-Probe($tag,$exe,$dir,$request='',$code=0,$reply=$null){
    Confirm-Condition ($script:used -lt $cap.limits.calls -and ($spent+$timer.ElapsedMilliseconds) -lt $cap.limits.elapsed_ms) 'station cap'
    $b=Invoke-Native $exe $dir $tag $utf8.GetBytes($request) binary @(0..12)
    $c=$log.calls[$tag]
    $c.input=$request
    $c.output=$utf8.GetString($b)
    Confirm-Condition ($c.exit -eq $code) "$tag expected $code got $($c.exit) after $($c.output)"
    if($null -ne $reply){Confirm-Condition ($c.output -ceq $reply) "$tag output $($c.output)"}
}
function Test-Capsule($path,$folder){
    $buf=[IO.File]::ReadAllBytes($path)
    Confirm-Condition ($units.Count -eq 28 -and $buf.Length -le 131072 -and $utf8.GetString($buf,0,4) -ceq 'CCS1') 'header'
    $off=88
    for($i=0;$i -lt 28;$i++){
        $k=4+3*$i
        $n=[BitConverter]::ToUInt16($buf,$k)+65536*$buf[($k+2)]
        $expected=[IO.File]::ReadAllBytes(("$folder\{0:d3}" -f $i))
        Confirm-Condition ($expected.Length -eq $n -and [Linq.Enumerable]::SequenceEqual([byte[]]$buf[$off..($off+$n-1)],$expected)) "unit $i"
        $off+=$n
    }
    Confirm-Condition ($off -eq $buf.Length) 'container tail'
}
function Get-Products($dir){
    $all=Get-Inventory $dir
    $names=@('source','station.exe','audit.exe','ccl.exe','ready')+@($prev.apps.Keys|ForEach-Object {"$_.exe"})
    Confirm-Condition ($all.Count -eq $names.Count -and !(Compare-Object @($all.Keys) $names)) 'enumerated products'
    Confirm-Condition ($all['ccl.exe'] -ceq $prev.tool -and $all['ready'] -ceq (Get-Digest $utf8.GetBytes("ST1`n"))) 'compiler or marker'
    foreach($key in $prev.apps.Keys){Confirm-Condition ($all["$key.exe"] -ceq $prev.apps[$key].sha) "application $key"}
    foreach($name in 'station.exe','audit.exe'){
        $imports=@(Read-Imports "$dir\$name")
        Confirm-Condition (($imports -join ',') -ceq (($apiNames|ForEach-Object{"KERNEL32.dll/$_"}) -join ',')) "$name imports"
    }
    return $all
}
$sequence="3`n2`n"+((4..12|ForEach-Object{"$_`n"}) -join '')
