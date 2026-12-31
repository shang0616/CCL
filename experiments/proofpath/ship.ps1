param([string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\library.ps1"
function Write-Kit{
    Confirm-Condition ((Get-Identity $kit) -ceq $base.zip) 'base'
    $seed="$out\parent"
    [IO.Compression.ZipFile]::ExtractToDirectory($kit,$seed)
    $dir="$out\archive"
    foreach($k in 'station.exe','source','prep/a','prep/plan'){Copy-Input $seed $dir $k}
    foreach($kind in 'agent','meter','judge','codec'){Write-Project $kind "$dir\$kind"}
    New-Folder "$dir\bin"
    Set-Block "$dir\work"
    Copy-Input proofpath $dir 使用说明.txt
    [IO.File]::WriteAllText("$dir\go.txt",(Request-Lines 3 7))
    [IO.File]::WriteAllText("$dir\layout.txt","0`n")
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
}

function Invoke-Shell($dir,$tag,$expected){
    Check-Limit
    Confirm-Condition ($used+3 -le $cap.limits.calls) 'pipe budget'
    $script:used+=3
    $cmd='..\meter\linked.exe < ..\go.txt | ..\agent\linked.exe | ..\judge\linked.exe'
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
    $priorBuild=Get-Content "$repo\v07\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($kind in 'agent','meter','judge'){
        Compile-Lab $kind "$out\$kind"
        Confirm-Condition ($log.images[$kind] -ceq $priorBuild.images[$kind]) "cross build $kind"
    }
    Build-Codec "$out\codec"
    Check-Set $log.images $priorBuild.images 'cold images'
    $a="$out\work"
    Call-Lab layout codec $a "0`n" 0 $priorBuild.calls.'block3-layout'.stdout
    Invoke-Shell $a pipe '662 6 3 0 0 394 128 15 5 42 256 15 42 1 1'
    Confirm-Condition ($log.pipe.stdout -ceq $priorBuild.calls.'block3-judge'.stdout) 'all decisions'
    Call-Lab encode codec $a ([IO.File]::ReadAllText("$out\go.txt")) 0 $priorBuild.calls.'block3-encode'.stdout
    Save-Slots $a final
    $log.ok=$true
}
Open-ProofPath $Run
try{
    $zip="$ev\CCL-ProofPath-1.zip"
    Write-Kit
    Test-Cold "$out\cold"
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
