# Check a conditional successor using previously verified heads, not the candidate's own scorer.
# The build directory is the output of the checked base rebuild. No state file is written.
param([Parameter(Mandatory)][string]$Bundle,[Parameter(Mandatory)][string]$Built,[Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$w=[Diagnostics.Stopwatch]::StartNew()
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$bin=(Resolve-Path $Built).Path
$zip=(Resolve-Path $Bundle).Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$kit="$dir\cold path"
$prior=Get-Content "$root\docs\evidence\forge\a02\result.json" -Raw|ConvertFrom-Json -AsHashtable
$previous=Get-Content "$root\docs\evidence\forge\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
$log=[ordered]@{zip=(Get-FileHash $zip).Hash;files=[ordered]@{};inputs=[ordered]@{};images=[ordered]@{};
    calls=[ordered]@{};passed=$false;environment=@('SystemRoot','PATH=')}
function Invoke-Candidate($name,$exe,[string[]]$argv,[string]$words){
    if($w.Elapsed.TotalSeconds -ge 65 -or $log.calls.Count -ge 25){throw 'resource limit'}
    $si=[Diagnostics.ProcessStartInfo]::new($exe)
    $si.UseShellExecute=$false
    $si.WorkingDirectory=$dir
    $si.CreateNoWindow=$true
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardOutput=$si.RedirectStandardError=$si.RedirectStandardInput=$true
    foreach($v in $argv){$si.ArgumentList.Add($v)}
    $start=$w.ElapsedMilliseconds
    $p=[Diagnostics.Process]::Start($si)
    try{
        $o=$p.StandardOutput.ReadToEndAsync()
        $e=$p.StandardError.ReadToEndAsync()
        if($words.Length){
            $data=[Text.Encoding]::ASCII.GetBytes(($words.Trim() -replace '\s+', "`n")+"`n")
            $p.StandardInput.BaseStream.Write($data,0,$data.Length)
        }
        $p.StandardInput.Close()
        if(!$p.WaitForExit(5000)){$p.Kill($true);throw 'timeout'}
        $record=[ordered]@{image=(Get-FileHash $exe).Hash;stdin=$words;exit=$p.ExitCode;stdout=$o.Result;stderr=$e.Result;
            cpu_ms=$p.TotalProcessorTime.TotalMilliseconds;elapsed_ms=($w.ElapsedMilliseconds-$start)}
        $log.calls[$name]=$record
        return $record
    }finally{$p.Dispose()}
}
function Get-Previous($name){
    return ($previous.calls|Where-Object case -eq $name).text.Trim().Replace("`n",' ')
}
function Get-History($packet){
    $fields=$packet.Split(' ')
    return $fields[(1+10*[int]$fields[0])..($fields.Count-1)] -join ' '
}
function Test-Proposal($name,$role,$here,$base,$question,$expected){
    $data="$here $base $question"
    $row=Invoke-Candidate $name "$dir\conditional\$role.exe" @() $data
    $row.expected=$expected
    if($expected -eq 'invalid'){
        if($row.exit -ne 2 -or $row.stdout){throw "malformed accepted $name"}
        return
    }
    if($row.exit -or $row.stderr){throw "$name process"}
    $actual=$row.stdout.Trim().Replace("`n",' ')
    if($expected -is [int]){
        $tail=Get-History $here
        $revision=if($tail -eq '0'){0}else{[int]$tail.Split(' ')[3]}
        $expected="1 $revision $expected -1 -1 -1 -1 -1 -1 -1 -1 $tail"
    }
    if($actual -cne $expected){throw "mismatch $name [$actual] expected [$expected]"}
    return $actual
}
try{
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$kit)
    $expectedFiles=@($prior.files.Keys)+@('forge/handoff.cmd','forge/handoff.cclng','forge/接续.txt')
    foreach($file in Get-ChildItem $kit -Recurse -File){
        $key=[IO.Path]::GetRelativePath($kit,$file.FullName).Replace('\','/')
        if($key -notin $expectedFiles){throw "unexpected file $key"}
        $hash=(Get-FileHash $file.FullName).Hash
        $want=if($prior.files[$key]){$prior.files[$key]}else{(Get-FileHash "$root\$key").Hash}
        if($want -ne $hash){throw "kit drift $key"}
        $log.files[$key]=$hash
    }
    if($log.files.Count -ne $expectedFiles.Count){throw 'incomplete kit'}
    foreach($file in 'forge.exe','join.exe','inspect.exe'){
        $hash=(Get-FileHash "$bin\$file").Hash
        if($hash -ne $prior.images[$file].sha256){throw "base drift $file"}
        $log.inputs[$file]=$hash
    }
    $linked=@{view='62D064193C1DEFC3DF7CF53E558AE395ABF72A3F0C43D5CE03E2CA50360869F8'
              observe='FB2484D0351EA59E79AE955352608CE210ACB3D056C156864BABA88C356C8530'}
    foreach($role in 'view','observe'){
        $hash=(Get-FileHash "$bin\$role.cclng").Hash
        if($hash -ne $linked[$role]){throw "base drift $role"}
        $log.inputs["$role.cclng"]=$hash
    }
    $build=Invoke-Candidate 'build' "$env:SystemRoot\System32\cmd.exe" @('/d','/c','call','.\cold path\forge\handoff.cmd',$bin,'.\conditional') ''
    if($build.exit){throw 'conditional build'}
    foreach($role in 'view','observe'){
        $log.images[$role]=@{hash=(Get-FileHash "$dir\conditional\$role.exe").Hash;
            source=(Get-FileHash "$dir\conditional\$role.cclng").Hash;
            layout=@(Get-Content "$dir\conditional\$role.layout"|ForEach-Object {[int]$_})}
    }
    $empty='0 0'
    $opener='12 0 1 9 1 1 4 1 2 3 4 5 17'
    $q='11 1 2 9 1 1 1 2 3 4 5 17'
    $qOther='11 1 2 9 1 2 1 2 3 4 5 17'
    $qChanged='11 1 2 9 1 1 1 2 3 4 5 7'
    $extra='11 2 2 9 1 2 1 2 3 4 5 17'
    $undo='5 3 3 9 1 1'
    $h=Test-Proposal open view $empty $empty $opener (Get-Previous 'restart-0')
    [void](Test-Proposal open-again view $h $empty $opener 9)
    $accepted=Test-Proposal before-write observe $h $h $q (Get-Previous 'restart-1')
    [void](Test-Proposal lost-before observe $h $h $q $accepted)
    [void](Test-Proposal lost-after observe $accepted $h $q 9)
    [void](Test-Proposal wrong-root observe $accepted $h $qOther 3)
    [void](Test-Proposal no-grant view $h $h $q 4)
    [void](Test-Proposal lost-grant view $accepted $h $q 4)
    $fork=Test-Proposal other-branch observe $h $h $qChanged (Get-Previous 'rollback')
    [void](Test-Proposal losing-writer observe $accepted $h $qChanged 3)
    [void](Test-Proposal same-revision observe $accepted $fork $extra 3)
    [void](Test-Proposal future-base observe $h $accepted $q 3)
    $other=Test-Proposal corroborate observe $accepted $accepted $extra (Get-Previous 'same-value')
    $remain=Test-Proposal withdraw observe $other $other $undo (Get-Previous 'survivor')
    [void](Test-Proposal no-resurrection observe $remain $h $q 3)
    [void](Test-Proposal repeat-withdraw observe $remain $other $undo 9)
    [void](Test-Proposal same-id-wrong-op observe $remain $other '5 3 4 9 1 1' 3)
    [void](Test-Proposal changed-display observe $accepted $accepted.Replace('17 1 26','66 2 26') $extra $other)
    [void](Test-Proposal query view $remain $remain '4 4 0 9 1' ("1 4 0 9 1 7 1 7 2 17 2 "+(Get-History $remain)))
    [void](Test-Proposal wrong-history observe ($accepted -replace ' \d+$',' 0') $accepted $extra 'invalid')
    [void](Test-Proposal wrong-base observe $accepted ($accepted -replace ' \d+$',' 0') $extra 'invalid')
    [void](Test-Proposal trailing observe $h $h "$q $q" 'invalid')
    $log.passed=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{
    $log.wall_ms=$w.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 10|Set-Content "$dir\result.json" -Encoding utf8NoBOM
    Write-Output "passed=$($log.passed) calls=$($log.calls.Count) wall_ms=$($log.wall_ms)"
}
