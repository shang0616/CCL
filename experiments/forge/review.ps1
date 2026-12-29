# Supplement the original 80 calls, carrying forward only byte-identical outputs.
param([Parameter(Mandatory)][string]$Bundle,[Parameter(Mandatory)][string]$Out,[string]$Recheck)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$zip=(Resolve-Path $Bundle).Path
$tree="$dir\cold path"
$bin="$tree\out"
$prev=Get-Content "$root\docs\evidence\forge\v01\result.json" -Raw | ConvertFrom-Json -AsHashtable
$dump=(Get-Command objdump.exe -CommandType Application|Select-Object -First 1).Source
$w=[Diagnostics.Stopwatch]::StartNew()
$log=[ordered]@{zip=(Get-FileHash $zip).Hash;external_disassembler=(Get-FileHash $dump).Hash;
                files=[ordered]@{};images=[ordered]@{};controls=[ordered]@{};passed=$false}
function Invoke-Check($exe,[string[]]$argv,[byte[]]$data){
    if($w.Elapsed.TotalSeconds -gt 60){throw 'time bound'}
    $si=[Diagnostics.ProcessStartInfo]::new($exe)
    $si.UseShellExecute=$false
    $si.WorkingDirectory=$dir
    $si.CreateNoWindow=$true
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardOutput=$si.RedirectStandardError=$si.RedirectStandardInput=$true
    foreach($v in $argv){$si.ArgumentList.Add($v)}
    $p=[Diagnostics.Process]::Start($si)
    try{
        $o=$p.StandardOutput.ReadToEndAsync()
        $e=$p.StandardError.ReadToEndAsync()
        $p.StandardInput.BaseStream.Write($data,0,$data.Length)
        $p.StandardInput.Close()
        if(!$p.WaitForExit(15000)){$p.Kill($true);throw 'timeout'}
        return [ordered]@{exit=$p.ExitCode;stdout=$o.Result;stderr=$e.Result;cpu_ms=$p.TotalProcessorTime.TotalMilliseconds}
    }finally{$p.Dispose()}
}
function Test-Edit($name,$offset,$value,[bool]$passes=$false){
    $copy=[byte[]]$original.Clone()
    if($offset -lt 0){$copy=$copy[0..($copy.Length-2)]}
    else{
        if($copy[$offset] -eq $value){throw "empty edit $name"}
        $copy[$offset]=$value
    }
    # Only read as data. Never materialize or run this altered file.
    $outcome=Invoke-Check "$bin\inspect.exe" @() $copy
    $log.controls[$name]=@{offset=$offset;replacement=$value;expected_pass=$passes;response=$outcome}
    if(($passes -and $outcome.exit) -or (!$passes -and ($outcome.exit -ne 2 -or $outcome.stdout))){throw "control $name"}
}
try{
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$tree)
    foreach($file in Get-ChildItem $tree -File -Recurse){
        $path=[IO.Path]::GetRelativePath($tree,$file.FullName).Replace('\','/')
        $hash=(Get-FileHash $file.FullName).Hash
        $log.files[$path]=$hash
        if($path -eq 'forge.exe'){
            if($hash -ne $prev.files[$path]){throw 'bootstrap drift'}
        }elseif(($path -ne 'forge/inspect.cclng' -and !$prev.files.Contains($path)) -or
                (Get-FileHash "$root\$path").Hash -ne $hash){throw "bundle drift $path"}
    }
    if($log.files.Count -ne $prev.files.Count+1){throw 'incomplete bundle'}
    if($Recheck){
        $prior=(Resolve-Path $Recheck).Path
        $report=Get-Content "$prior\result.json" -Raw | ConvertFrom-Json -AsHashtable
        if($report.zip -ne $log.zip -or $report.cold.exit -ne 0){throw 'no matching cold build'}
        $log.recheck=(Get-FileHash "$prior\result.json").Hash
        $bin="$prior\cold path\out"
    }else{
        $log.cold=Invoke-Check "$env:SystemRoot\System32\cmd.exe" @('/d','/c','call','.\cold path\forge\rebuild.cmd','.\cold path\forge.exe','.\cold path\out') @()
        if($log.cold.exit){throw 'build failed'}
        $log.cold_ms=$w.ElapsedMilliseconds
    }
    foreach($file in Get-ChildItem $bin -Filter '*.exe'){
        $name=$file.Name
        $hash=(Get-FileHash $file.FullName).Hash
        if($name -ne 'inspect.exe' -and $hash -ne $prev.images[$name].hash){throw "changed $name"}
        $counts=@(Get-Content "$bin\$($file.BaseName).layout" | ForEach-Object {[int]$_})
        $lines=& $dump -w -d $file.FullName
        if($LASTEXITCODE){throw 'objdump failed'}
        # Exclude the file heading, including the Windows drive prefix D:.
        $all=@($lines -match '^\s*[0-9a-f]+:\s+[0-9a-f]{2}\s')
        if($name -eq 'desk.exe'){$log.first_lines=@($lines|Select-Object -First 10)}
        $direct=@($all -match '\s(j[a-z]+|call)\s+0x')
        $indirect=@($all -match '\scall\s+\*')
        $other=@($all.Count,$direct.Count,$indirect.Count)
        $log.images[$name]=@{sha256=$hash;layout=$counts;objdump=$other}
        if(($counts -join ',') -ne ($other -join ',') -or ($all -match '\(bad\)')){throw "layout count $name"}
    }
    if($log.images.Count -ne 9){throw 'incomplete image set'}
    $original=[IO.File]::ReadAllBytes("$bin\forge.exe")
    $data=$original.Length-512
    Test-Edit 'short' -1 0
    Test-Edit 'entry' 168 1
    Test-Edit 'gap' 445 240
    Test-Edit 'code-permission' 431 224
    Test-Edit 'wrong-library' ($data+192) 76
    Test-Edit 'wrong-import' ($data+226) 77
    Test-Edit 'import-slot' (512+48) 101
    Test-Edit 'inside-instruction' (512+34) 151
    Test-Edit 'out-of-code' (512+37) 32
    Test-Edit 'unknown-op' 512 0
    # Changing the fuel constant keeps instruction boundaries intact.
    Test-Edit 'different-fuel' (512+23) 1 $true
    $demo=[IO.File]::ReadAllBytes("$tree\forge\demo\open.ints")+[IO.File]::ReadAllBytes("$tree\forge\demo\late.ints")
    $log.demo=Invoke-Check "$bin\observe.exe" @() $demo
    if($log.demo.exit -or $log.demo.stdout -cne ($prev.calls|Where-Object case -eq 'demo').text){throw 'demo'}
    $log.passed=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{
    $log.wall_ms=$w.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 10|Set-Content "$dir\result.json" -Encoding utf8NoBOM
    Write-Output "passed=$($log.passed) images=$($log.images.Count) edits=$($log.controls.Count) wall_ms=$($log.wall_ms)"
}
