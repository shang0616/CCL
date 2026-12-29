# External observer only. No correct values enter either child.
param([Parameter(Mandatory)][string]$Release,[Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$watch=[Diagnostics.Stopwatch]::StartNew()
$log=[ordered]@{platform=[Environment]::OSVersion.VersionString;arch=[Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture.ToString()
    supervisor=$PSVersionTable.PSVersion.ToString();environment=@('SystemRoot','PATH=');images=[ordered]@{};calls=@();passed=$false}
foreach($exe in 'ccl.exe','examples/chuzhi.exe'){
    $name=Split-Path $exe -Leaf
    [IO.File]::Copy((Resolve-Path "$Release/$exe").Path,"$dir\$name")
    $log.images[$name]=(Get-FileHash -LiteralPath "$dir\$name").Hash.ToLowerInvariant()
}
function Invoke-Isolated([string]$case,[string[]]$arguments,[string]$text='', [int]$expected=0, [string]$name='chuzhi.exe'){
    if ($watch.Elapsed.TotalSeconds -gt 225 -or $log.calls.Count -ge 100){throw 'stop at budget'}
    $si=[Diagnostics.ProcessStartInfo]::new("$dir\$name")
    $si.WorkingDirectory=$dir
    $si.UseShellExecute=$false
    $si.CreateNoWindow=$true
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardInput=$si.RedirectStandardOutput=$si.RedirectStandardError=$true
    $si.StandardInputEncoding=$si.StandardOutputEncoding=$si.StandardErrorEncoding=[Text.UTF8Encoding]::new($false)
    foreach($arg in $arguments){$si.ArgumentList.Add($arg)}
    $w=[Diagnostics.Stopwatch]::StartNew()
    $p=[Diagnostics.Process]::Start($si)
    $stdout=$p.StandardOutput.ReadToEndAsync()
    $stderr=$p.StandardError.ReadToEndAsync()
    $p.StandardInput.Write($text)
    $p.StandardInput.Close()
    if (!$p.WaitForExit(10000)){ $p.Kill($true);$p.WaitForExit() }
    $w.Stop()
    $log.calls += [ordered]@{case=$case;exe=$name;args=$arguments;stdin=$text;stdout=$stdout.Result;stderr=$stderr.Result
        exit=$p.ExitCode;wall_ms=$w.ElapsedMilliseconds;cpu_ms=$p.TotalProcessorTime.TotalMilliseconds}
    $p.Dispose()
    if($log.calls[-1].exit -ne $expected){throw "exit mismatch $case $($stderr.Result)"}
    return $stdout.Result.Replace("\r","").TrimEnd()
}
function Assert-Output($actual,$expected){
    if($actual -cne $expected){throw "Expected [$expected], got [$actual]"}
}
try{
    $open=@('--live','--state','a.json')
    $grant=$open+'--observe'
    $q='0 1 9 1 1 4 1 2 3 4 5 17'
    Assert-Output (Invoke-Isolated 'first' $open $q) '1 1 9 1 7 1 7 0 -1 0'
    $log.start=[IO.File]::ReadAllText("$dir\a.json")
    [IO.File]::Copy("$dir\a.json","$dir\b.json")
    $read='1 0 9 1'
    $obs='1 2 9 1 1 1 2 3 4 5 17'
    Assert-Output (Invoke-Isolated 'repeat-denied' $open "$read`n$obs`n$read") "1 0 9 1 7 1 7 0 -1 0`n1 4 -1 -1 -1 -1 -1 -1 -1 -1`n1 0 9 1 7 1 7 0 -1 0"
    Assert-Output ([IO.File]::ReadAllText("$dir\a.json")) $log.start
    Assert-Output (Invoke-Isolated 'late-A' $grant $obs) '2 1 9 1 7 1 7 2 17 1'
    Assert-Output (Invoke-Isolated 'late-B' @('--live','--state','b.json','--observe') '1 2 9 1 1 1 2 3 4 5 7') '2 1 9 1 7 1 7 1 7 1'
    $checks=@(
        @('2 2 9 1 1 1 2 3 4 5 17','2 2 9 1 7 1 7 2 17 1'),
        @('2 2 9 1 1 1 2 3 4 5 6','2 7 -1 -1 -1 -1 -1 -1 -1 -1'),
        @('2 2 9 1 2 2 2 3 4 5 17','3 1 9 1 7 1 7 3 -1 3'),
        @('3 3 9 1 2','4 1 9 1 7 1 7 2 17 1'),
        @('4 3 9 1 1','5 1 9 1 7 1 7 0 -1 0'),
        @('5 4 9 1 1','6 1 9 1 7 1 7 2 17 1'),
        @('5 4 9 1 2','6 3 -1 -1 -1 -1 -1 -1 -1 -1'),
        @('6 1 9 2 1 0 1 2 3 4 5 17','7 1 9 2 17 1 17 0 -1 0'),
        @('7 4 9 1 2','7 6 -1 -1 -1 -1 -1 -1 -1 -1'),
        @('7 0 9 1','7 0 9 1 7 1 7 2 17 1'))
    Assert-Output (Invoke-Isolated 'revise' $grant (($checks|ForEach-Object {$_[0]}) -join "`n")) (($checks|ForEach-Object {$_[1]}) -join "`n")
    $log.final=[IO.File]::ReadAllText("$dir\a.json")
    $stream=@($q,$obs)+@($checks|ForEach-Object {$_[0]})
    $replay=Invoke-Isolated 'replay' @('--live','--observe','--state','copy.json') ($stream -join "`n")
    Assert-Output ([IO.File]::ReadAllText("$dir\copy.json")) $log.final
    Assert-Output ($replay.Split("`n")[-1]) $checks[-1][1]
    [IO.File]::WriteAllText("$dir\bad.json",$log.final.Substring(0,$log.final.Length-2))
    [void](Invoke-Isolated 'truncated' @('--live','--state','bad.json') '' 1)
    $desk=@('--state','desk.json')
    $preview=Invoke-Isolated 'teach' $desk "原文 |XX`n把青羽 X 改为 Y`n记住 第2个"
    if(!$preview.Contains('预览  |XY')){throw 'no preview'}
    $token=[regex]::Match($preview,'确认 [0-9a-f]{16}').Value
    if(!$token){throw 'no confirmation token'}
    $again=Invoke-Isolated 'desk-resume' $desk "$token`n查看`n原文 |XXX`n把青羽 X 改为 Y`n记住 右边最外`n历史"
    if(!$again.Contains('已失效') -or !$again.Contains('仍有歧义') -or !$again.Contains('预览  |XXY')){throw 'desk drift'}
    $again=Invoke-Isolated 'desk-revise' $desk "原文 柳XXXX`n把青羽 X 改为 Y`n撤回 #2`n恢复 #2`n更正 右边最近`n历史"
    if(!$again.Contains('预览  柳XXXY') -or !$again.Contains('仍有歧义') -or !$again.Contains('预览  柳YXXX') -or !$again.Contains('已撤回')){throw 'desk correction drift'}
    $log.conventions=[IO.File]::ReadAllText("$dir\desk.json")
    if($log.conventions.Contains('XXX') -or $log.conventions.Contains($token)){throw 'preview persisted'}
    [IO.File]::Copy("$root\examples\relay\start.ints","$dir\start.ints")
    for ($i=1;$i -le 4;$i++){
        $source=if($i -eq 1){'start.ints'}else{'-'}
        $expected=[IO.File]::ReadAllText("$root\docs\evidence\relay\direct-01\$i.ints").Replace("`r","").TrimEnd()
        Assert-Output (Invoke-Isolated "relay-$i" @('--relay',$source,'--state','queue.ints')) $expected
        Assert-Output ([IO.File]::ReadAllText("$dir\queue.ints").TrimEnd()) $expected
    }
    [IO.File]::Copy("$root\examples\relay\main.cclng","$dir\main.cclng")
    $actual=Invoke-Isolated 'direct-ccl' @('run','main.cclng','--input','start.ints','--steps','1500000','--no-project') '' 0 'ccl.exe'
    Assert-Output $actual ([IO.File]::ReadAllText("$root\docs\evidence\relay\direct-01\1.ints").Replace("`r","").TrimEnd())
    $log.passed=$true
}finally{
    $log.elapsed_ms=$watch.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 8 | Set-Content "$dir\result.json" -Encoding utf8NoBOM
    Write-Output "calls=$($log.calls.Count) passed=$($log.passed) ms=$($log.elapsed_ms)"
}
