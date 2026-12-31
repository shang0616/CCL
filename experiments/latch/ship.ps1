param([string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
function Write-Kit{
    Confirm-Condition ((Get-Identity $kit) -ceq $base.zip) 'base'
    $seed="$out\parent"
    [IO.Compression.ZipFile]::ExtractToDirectory($kit,$seed)
    $dir="$out\archive"
    foreach($k in 'station.exe','source','prep/a','prep/plan'){Copy-Input $seed $dir $k}
    foreach($kind in 'restore','issue','reader'){Write-Project $kind "$dir\$kind"}
    New-Folder "$dir\bin"
    Set-Case "$dir\work" 1 11
    Set-Case "$dir\deny" 1 9
    foreach($p in 'work','deny'){Set-Repair "$dir\$p"}
    Copy-Input latch $dir 使用说明.txt
    foreach($pair in @(@('inspect',0),@('issue',1),@('verify',3))){
        [IO.File]::WriteAllText("$dir\$($pair[0]).ints",(Wire 1 $pair[1]))
    }
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
}

function Invoke-Shell($dir,$tag,$expected){
    Check-Limit
    Confirm-Condition ($used+4 -le $cap.limits.calls) 'pipe budget'
    $script:used+=4
    Remember-World "$tag-before" $dir
    $cmd='..\restore\linked.exe < nul > nul & ..\reader\linked.exe < ..\inspect.ints & ..\issue\linked.exe < ..\issue.ints & ..\reader\linked.exe < ..\verify.ints'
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
    $log.shell.native+=4
    $log[$tag]=[ordered]@{command=$cmd;native=4;exit=$p.ExitCode;timeout=$timeout;stdout=$text.Result;stderr=$err.Result;wall_ms=$clock.ElapsedMilliseconds}
    $p.Dispose()
    Remember-World $tag $dir
    Confirm-Condition (!$timeout -and !$log[$tag].exit -and !$log[$tag].stderr) 'shell'
    Confirm-Condition ($log[$tag].stdout -ceq $expected) 'pipe exit line'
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
    foreach($kind in 'restore','issue','reader'){Compile-Role $kind "$out\$kind"}
    Check-Set $log.images $priorBuild.images 'cold roles'
    $log.shell=@{native=0}
    $r=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $deny=Get-Content "$repo\v02\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $a=$r.calls.inspect1.stdout
    Invoke-Shell "$out\work" allowed ($a+$r.calls.issue1.stdout+$r.calls.verify1.stdout)
    Confirm-Condition ((Get-Identity "$out\work\built") -ceq $target.images.live) 'issue'
    Invoke-Shell "$out\deny" denied ($a+$deny.calls.disabled.stdout+$deny.calls.absent.stdout)
    Confirm-Condition (!(Test-Path "$out\deny\built")) 'no bypass'
    $log.ok=$true
}
Open-Latch $Run
try{
    $zip="$ev\CCL-Latch-1.zip"
    Write-Kit
    Test-Cold "$out\cold"
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
