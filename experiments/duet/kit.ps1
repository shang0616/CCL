# One cold reconstruction from a fresh source kit, outside the comparison.
param([Parameter(Mandatory)][string]$Run,[string]$Build='b02')
. "$PSScriptRoot\..\tally\support.ps1"
$repo="$homeDir\docs\evidence\duet"
$cap=Get-Content experiments/duet/contract.json -Raw|ConvertFrom-Json -AsHashtable
Confirm-Condition ($Run -cmatch '^v[0-9]{2}$' -and $Build -cmatch '^b[0-9]{2}$') name
$out="$homeDir\target\duet\$Run";$ev="$repo\$Run"
Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) fresh
New-Folder $ev;New-Folder $out
$spent=0;$used=0;$builds=0
foreach($item in Get-ChildItem "$repo\*\result.json"){
    $r=Get-Content $item.FullName -Raw|ConvertFrom-Json -AsHashtable
    $spent+=$r.wall_ms;$used+=$r.calls.Count
    if($r.pipe){$used+=$r.pipe.native}
}
$root="$homeDir\target\duet\$Build"
$original=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
$live=Get-Content "$repo\v02\result.json" -Raw|ConvertFrom-Json -AsHashtable
$log=[ordered]@{run=$Run;kind='kit';os=[Environment]::OSVersion.VersionString;path='';prior=$used;ok=$false;inputs=[ordered]@{};images=$original.images;owner=$Build;calls=[ordered]@{};states=[ordered]@{}}
foreach($f in Get-ChildItem duet/*,experiments/duet/* -File){
    $log.inputs[$f.Name]=Get-Identity $f.FullName
}
function Check-Limit{
    Confirm-Condition ($used -lt $cap.limits.calls -and $spent+$timer.ElapsedMilliseconds -lt $cap.limits.elapsed_ms) 'calls/time'
    foreach($entry in @(@("$homeDir\target\duet",$cap.limits.scratch_mib),@($repo,$cap.limits.evidence_mib))){
        Confirm-Condition ((Get-ChildItem $entry[0] -File -Recurse|Measure-Object Length -Sum).Sum -lt $entry[1]*1MB) bytes
    }
}
function Invoke-Shell($dir){
    Check-Limit
    Confirm-Condition ($used+2 -le $cap.limits.calls) 'pipe budget'
    $script:used+=2
    $cmd='..\client\linked.exe < ..\events | ..\worker\linked.exe'
    $psi=[Diagnostics.ProcessStartInfo]::new("$env:SystemRoot\System32\cmd.exe","/d /s /c "+$cmd)
    $psi.WorkingDirectory=$dir
    $psi.Environment.Clear()
    $psi.Environment['SystemRoot']=$env:SystemRoot
    $psi.Environment['ComSpec']=$psi.FileName
    $psi.Environment['PATH']=''
    $psi.UseShellExecute=$false
    $psi.CreateNoWindow=$true
    $psi.RedirectStandardOutput=$psi.RedirectStandardError=$true
    $clock=[Diagnostics.Stopwatch]::StartNew()
    $p=[Diagnostics.Process]::Start($psi)
    $text=$p.StandardOutput.ReadToEndAsync()
    $err=$p.StandardError.ReadToEndAsync()
    $timeout=!$p.WaitForExit(15000)
    if($timeout){$p.Kill($true);$p.WaitForExit()}
    $log.pipe=[ordered]@{command=$cmd;native=2;exit=$p.ExitCode;timeout=$timeout;stdout=$text.Result;stderr=$err.Result;wall_ms=$clock.ElapsedMilliseconds}
    $p.Dispose()
    Confirm-Condition (!$timeout -and !$log.pipe.exit -and !$log.pipe.stderr) "cmd pipe"
}

try{
    $dir="$out\kit"
    $roles='client','worker'
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\seed" $dir $p}
    foreach($f in 'bin','demo\book','demo\bill'){New-Folder "$dir\$f"}
    $frame=$live.states['w0-4-48']
    foreach($row in $frame.source){
        $f,$s=$row.Split(':')
        New-Folder "$dir\demo\source"
        [IO.File]::WriteAllBytes("$dir\demo\source\$f",[Convert]::FromHexString($s))
    }
    foreach($k in $roles){
        Copy-Input "$root\$k" "$dir\$k" recipe
        [IO.File]::WriteAllText("$dir\$k\make.ints",$original.calls["$k-make"].stdin)
        foreach($f in Get-ChildItem "$root\$k\add" -File){Copy-Input "$root\$k" "$dir\$k" "add/$($f.Name)"}
    }
    Copy-Input duet $dir 使用说明.txt
    [IO.File]::WriteAllText("$dir\events",$live.calls['w0-4-48-client'].stdin)
    $zip="$ev\CCL-Duet-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
    $cold="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$cold)
    Check-Set (Get-Inventory $cold) $log.files 'kit'
    Run-Image build "$cold\station.exe" $cold "1`n" 0 $sequence
    Run-Image verify "$cold\station.exe" $cold "0`n" 0 $sequence
    Check-Set (Get-Products "$cold\bin") $base.station 'station'
    $cc="$cold\bin\ccl.exe"
    Run-Image prep $cc "$cold\prep"
    $prep="$cold\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'prep'
    $original=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $log.rebuilt=[ordered]@{}
    foreach($k in $roles){
        Copy-Input $cold "$cold\$k" source
        Run-Image "$k-make" $prep "$cold\$k" ([IO.File]::ReadAllText("$cold\$k\make.ints")) 0 $original.calls["$k-make"].stdout
        Run-Image "$k-build" $cc "$cold\$k"
        $log.rebuilt[$k]=Get-Identity "$cold\$k\linked.exe"
        Confirm-Condition ($log.rebuilt[$k] -ceq $log.images[$k]) 'cold actor'
    }
    $script:root=$cold
    $d="$cold\demo"
    Invoke-Shell $d

    Confirm-Condition ($log.pipe.stdout -ceq $live.calls['w0-4-48-worker'].stdout) 'delivery'
    $log.states.shell=Get-Inventory $d
    $expected=[ordered]@{}
    foreach($folder in $frame.Keys){
        foreach($row in $frame[$folder]){
            $f,$s=$row.Split(':')
            $expected["$folder/$f"]=Get-Digest ([Convert]::FromHexString($s))
        }
    }
    Check-Set $log.states.shell $expected 'cold replay'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
