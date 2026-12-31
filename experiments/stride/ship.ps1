param([string]$Run)
. "$PSScriptRoot\support.ps1"
function Write-Kit{
    Confirm-Condition ((Get-Identity $kit) -ceq $base.zip) 'base'
    $seed="$out\parent"
    [IO.Compression.ZipFile]::ExtractToDirectory($kit,$seed)
    $dir="$out\archive"
    foreach($k in 'station.exe','source','prep/a','prep/plan','work/w/000'){Copy-Input $seed $dir $k}
    foreach($kind in 'agent','meter','judge'){Write-Project $kind "$dir\$kind"}
    foreach($k in 'bin','work/ask','work/end','work/bill','work/sample'){New-Folder "$dir\$k"}
    Set-Reading "$dir\work" 1 $first
    Set-Reading "$dir\work" 2 $other
    Set-Reading "$dir\work" 3 $second
    Copy-Input stride $dir 使用说明.txt
    [IO.File]::WriteAllText("$dir\work\permit",$scope)
    [IO.File]::WriteAllText("$dir\go.txt","1`n")
    [IO.File]::WriteAllText("$dir\inspect.txt","0`n")
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
}

function Invoke-Shell($dir){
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
    $log.pipe=[ordered]@{command=$cmd;native=3;exit=$p.ExitCode;timeout=$timeout;stdout=$text.Result;stderr=$err.Result;wall_ms=$clock.ElapsedMilliseconds}
    $p.Dispose()
    Save-Slots $dir cold
    Confirm-Condition (!$timeout -and !$log.pipe.exit -and !$log.pipe.stderr) 'shell'
    Confirm-Condition ($log.pipe.stdout.EndsWith("641 1 4 3 5 5 9 1 2`n")) 'pipe exit line'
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
    $priorBuild=Get-Content "$repo\b02\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($kind in 'agent','meter','judge'){
        Compile-Lab $kind "$out\$kind"
        Confirm-Condition ($log.images[$kind] -ceq $priorBuild.images[$kind]) "cross build $kind"
    }
    $a="$out\work"
    Invoke-Shell $a
    Confirm-First $a
    Call-Lab inspect agent $a ([IO.File]::ReadAllText("$out\inspect.txt")) 0 "641 0 4 3 5 5 9 1 2`n"
    $log.ok=$true
}
Open-Stride $Run
try{
    $zip="$ev\CCL-Stride-1.zip"
    Write-Kit
    Test-Cold "$out\cold"
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
