param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v03')
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\relay.ps1"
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
Open-Fetch $Run
try{
    Get-Actors $Build
    $dir="$out\kit"
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\seed" $dir $p}
    New-Folder "$dir\bin"
    New-Input "$dir\demo" $tasks.branch 1
    foreach($k in $roles){
        foreach($p in 'recipe','make.ints'){Copy-Input "$root\$k" "$dir\$k" $p}
        foreach($f in Get-ChildItem "$root\$k\add" -File){Copy-Input "$root\$k" "$dir\$k" "add/$($f.Name)"}
    }
    Copy-Input fetch $dir 使用说明.txt
    [IO.File]::WriteAllText("$dir\events",(Get-Lines $tasks.branch))
    $zip="$ev\CCL-Fetch-1.zip"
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
    Save-Frame $d shell
    $live=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Check-Set $log.states.shell $live.states['branch-retry'] 'native shell'
    $wire=[IO.File]::ReadAllText("$cold\events")
    Inspect-Log shellcheck $d $wire
    $d="$out\relay"
    New-Input $d $tasks.branch 1
    Invoke-Pair cold $d $wire
    Confirm-Condition ($log.calls['cold-worker'].stdout -ceq $log.pipe.stdout) 'pipe bytes'
    Check-Set $log.states.cold $log.states.shell 'same commit'
    Inspect-Log checked $d $wire
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
