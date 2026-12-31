param([string]$Run)
. "$PSScriptRoot\support.ps1"
function Write-Kit{
    Confirm-Condition ((Get-Identity $kit) -ceq $base.zip) 'base'
    $seed="$out\parent"
    [IO.Compression.ZipFile]::ExtractToDirectory($kit,$seed)
    $dir="$out\archive"
    foreach($k in 'station.exe','source','prep/a','prep/plan','work/w/000'){Copy-Input $seed $dir $k}
    foreach($kind in 'agent','meter','judge'){Write-Project $kind "$dir\$kind"}
    New-Folder "$dir\bin"
    Set-World "$dir\work"
    Copy-Input weave $dir 使用说明.txt
    [IO.File]::WriteAllText("$dir\go.txt","1`n")
    [IO.File]::WriteAllText("$dir\inspect.txt","0`n")
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
}

function Invoke-Shell($dir,$tag,$expected){
    Check-Limit
    Confirm-Condition ($used+3 -le $cap.limits.calls) 'pipe budget'
    $script:used+=3
    $cmd='..\agent\linked.exe < ..\go.txt | ..\meter\linked.exe | ..\judge\linked.exe'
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
    $log[$tag]=[ordered]@{command=$cmd;native=3;exit=$p.ExitCode;timeout=$timeout;stdout=$text.Result;stderr=$err.Result;wall_ms=$clock.ElapsedMilliseconds}
    $p.Dispose()
    Save-Slots $dir "state-$tag"
    Confirm-Condition (!$timeout -and !$log[$tag].exit -and !$log[$tag].stderr) 'shell'
    Confirm-Condition ($log[$tag].stdout.EndsWith("$expected`n")) 'pipe exit line'
}
function Test-Cold($out){
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$out)
    Check-Set (Get-Inventory $out) $log.files 'extraction'
    Run-Image build "$out\station.exe" $out "1`n" 0 $sequence
    Run-Image verify "$out\station.exe" $out "0`n" 0 $sequence
    Check-Set (Get-Products "$out\bin") $base.station 'station'
    $cc="$out\bin\ccl.exe"
    Run-Image prep $cc "$out\prep"
    $prep="$out\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'loader'
    $priorBuild=Get-Content "$repo\b01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($kind in 'agent','meter','judge'){
        Compile-Lab $kind "$out\$kind"
        Confirm-Condition ($log.images[$kind] -ceq $priorBuild.images[$kind]) "cross build $kind"
    }
    $a="$out\work"
    Invoke-Shell $a pipe '653 1 5 1 4 0 1 1'
    Call-Lab inspect agent $a ([IO.File]::ReadAllText("$out\inspect.txt")) 0 ($log.pipe.stdout.Substring($log.pipe.stdout.IndexOf("652 1 ")).Replace("653 1 ","653 0 "))
    Copy-Input $a $a bill/000 open/000
    Invoke-Shell $a late '653 1 6 0 6 0 0 0'
    Call-Lab final agent $a "0`n" 0 ($log.late.stdout.Substring($log.late.stdout.IndexOf("652 1 ")).Replace("653 1 ","653 0 "))
    $log.ok=$true
}
Open-Weave $Run
try{
    $zip="$ev\CCL-Weave-1.zip"
    Write-Kit
    Test-Cold "$out\cold"
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
