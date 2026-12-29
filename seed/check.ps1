# External observer only. No correct values enter either child.
param([Parameter(Mandatory)][string]$Bin,[string]$Out)
if(!$Out){$Out=Join-Path $Bin ("check-"+[guid]::NewGuid())}
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..").Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$watch=[Diagnostics.Stopwatch]::StartNew()
$log=[ordered]@{platform=[Environment]::OSVersion.VersionString;arch=[Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture.ToString()
    supervisor=$PSVersionTable.PSVersion.ToString();environment=@('SystemRoot','PATH=');images=[ordered]@{};calls=@();passed=$false}
foreach($exe in 'ccl.exe','chuzhi.exe'){
    $name=Split-Path $exe -Leaf
    [IO.File]::Copy((Resolve-Path "$Bin/$exe").Path,"$dir\$name")
    $log.images[$name]=(Get-FileHash -LiteralPath "$dir\$name").Hash.ToLowerInvariant()
}
function Invoke-Isolated([string]$case,[string[]]$arguments,[string]$text='', [int]$expected=0, [string]$name='chuzhi.exe'){
    if ($watch.Elapsed.TotalSeconds -gt 225 -or $log.calls.Count -ge 100){throw 'stop at budget'}
    $si=New-Isolated $name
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
    return $stdout.Result.Replace([string][char]13,'').TrimEnd()
}
function Assert-Output($actual,$expected){
    if($actual -cne $expected){throw "Expected [$expected], got [$actual]"}
}

function New-Isolated($name) {
    $si=[Diagnostics.ProcessStartInfo]::new("$dir\$name")
    $si.WorkingDirectory=$dir
    $si.UseShellExecute=$false
    $si.CreateNoWindow=$true
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardInput=$si.RedirectStandardOutput=$si.RedirectStandardError=$true
    $si.StandardInputEncoding=$si.StandardOutputEncoding=$si.StandardErrorEncoding=[Text.UTF8Encoding]::new($false)
    return $si
}
function Test-Run($case,$source,$expected,$fault='', [string[]]$extra=@(),$language='en') {
    $code="#!ccl locale=$language`n"+$source+"`n"
    [IO.File]::WriteAllText("$dir\$case.cclng",$code)
    $log.samples[$case]=$code
    $flags=@('run',"$case.cclng",'--no-project','--json')+$extra
    $r=(Invoke-Isolated $case $flags '' ([int][bool]$fault) 'ccl.exe')|ConvertFrom-Json
    if($r.status -eq 'error'){
        if(!$fault){throw "unexpected rejection $case"}
        Assert-Output $r.diagnostic.code $fault
        return
    }
    if($null -eq $r.stats -or $r.stats.live_buffers -ne 0 -or $r.stats.live_bytes -ne 0 -or
       $r.stats.allocations -ne $r.stats.freed_buffers){throw "resource mismatch $case"}
    Assert-Output ([string]$r.fault.code) $fault
    Assert-Output ($r.output -join '/') $expected
}
function Test-Confirmation {
    $si=New-Isolated 'chuzhi.exe'
    $p=[Diagnostics.Process]::Start($si)
    $stderr=$p.StandardError.ReadToEndAsync()
    $w=[Diagnostics.Stopwatch]::StartNew()
    $line="原文 |XX`n把青羽 X 改为 Y`n第2个`n"
    $p.StandardInput.Write($line)
    $p.StandardInput.Flush()
    $stdout=''
    try {
        while ($stdout -notmatch '确认 ([0-9a-f]{16})'){
            $r=$p.StandardOutput.ReadLineAsync()
            if(!$r.Wait(4000) -or $null -eq $r.Result -or $stdout.Length -gt 8192){throw 'token missing'}
            $stdout+=$r.Result+"`n"
        }
        $reply="确认 $($Matches[1])`n确认 $($Matches[1])`n查看`n"
        $p.StandardInput.Write($reply)
        $p.StandardInput.Close()
        $end=$p.StandardOutput.ReadToEndAsync()
        if(!$p.WaitForExit(4000)){throw 'prompt timeout'}
        $stdout+=$end.Result
        if($p.ExitCode -or [regex]::Matches($stdout,'已修改内存副本  \|XY').Count -ne 1 -or
            !$stdout.Contains('确认码不匹配或已失效')){throw 'not a one-use confirmation'}
    }finally{
        if(!$p.HasExited){$p.Kill($true);$p.WaitForExit()}
        $log.calls+=[ordered]@{case='once';exe='chuzhi.exe';stdin=$line+$reply;stdout=$stdout;stderr=$stderr.Result;
            exit=$p.ExitCode;wall_ms=$w.ElapsedMilliseconds;cpu_ms=$p.TotalProcessorTime.TotalMilliseconds}
        $p.Dispose()
    }
}
try{
    $log.samples=[ordered]@{}
    $self=(Invoke-Isolated 'layout' @('rebuild') '' 0 'ccl.exe')|ConvertFrom-Json
    if(!$self.verified -or !$self.bad_target_rejected -or $self.descriptor.Count -lt 4){throw 'layout'}
    Assert-Output $self.first_fetch 'symbolic blocks'
    Assert-Output ($self.back_edge -join ',') '9,3,4,3,2,0,-1,0,-1,-1'
    $d=$self.descriptor
    $labels=@(0)
    for($i=0;$i -lt $d.Count;$i+=2){$labels+=($labels[-1]+1+$d[$i])}
    $tape=@($labels[-1])
    for($i=1;$i -lt $d.Count;$i+=2){
        $a=$d[$i]
        if($a -lt 2){$tape+=@($a,-1,-1)}
        elseif($a -lt 4098){$tape+=@(2,$labels[$a-2],-1)}
        else{$a-=4098;$tape+=@(3,$labels[$a -shr 12],$labels[$a -band 4095])}
    }
    foreach($generation in 'generation1','generation2'){Assert-Output ($self.$generation -join ',') ($tape -join ',')}
    Test-Run 'product' @'
fn product(n: I64) -> I64:
    var v = 1
    for i in 1..n+1:
        v = v*i
    return v

fn main():
    print(product(7))
    print(product(0))
'@ '5040/1'
    Test-Run 'zh' "函数 主程序():`n    令 数列 = [21, 30, 8]`n    输出(总和(数列))" '59' '' @() 'zh-CN'
    Test-Run 'guard' "fn main():`n    print(false and 1/0==2)`n    print(true or 2/0==1)`n    print(4.5/3.0)" 'false/true/1.5'
    Test-Run 'own' "fn main():`n    var a = [22, 9]`n    let b = clone(a)`n    set(mut a,0,1)`n    print(sum(a))`n    print(sum(b))" '10/31'
    Test-Run 'move' "fn main():`n    let a = [5]`n    let b = take a`n    print(len(a))" '' 'E_MOVED'
    Test-Run 'borrow' "fn main():`n    var a = [5]`n    set(mut a,0,len(a))" '' 'E_BORROW'
    Test-Run 'badtype' "fn main():`n    print(2+true)" '' 'E_TYPE'
    Test-Run 'overflow' "fn main():`n    print(21)`n    print(9223372036854775807+1)" '21' 'E_OVERFLOW'
    Test-Run 'depth' "fn again():`n    again()`nfn main():`n    again()" '' 'E_DEPTH' @('--depth','5')
    Test-Run 'limit' "fn main():`n    while true:`n        let a = [2]" '' 'E_STEPS' @('--steps','130')
    Test-Run 'output' "fn main():`n    print(999)" '' 'E_OUTPUT' @('--output-bytes','3')
    $arr="fn main():`n    let a = [7,3]`n    let b = clone(a)`n    print(b[2])"
    Test-Run 'clone' $arr '' 'E_ALLOC' @('--fail-allocation','2')
    Test-Run 'quota' $arr '' 'E_QUOTA' @('--quota-bytes','24')
    Test-Run 'bounds' $arr '' 'E_BOUNDS'
    $bound="fn main():`n    let a = read_ints()`n    print(sum(a))"
    [IO.File]::WriteAllText("$dir\ok.ints"," +8 `r`n-12`n1")
    [IO.File]::WriteAllBytes("$dir\bad.ints",[byte[]]@(49,10,193,130))
    Test-Run 'bound' $bound '-3' '' @('--input','ok.ints')
    Test-Run 'missing' $bound '' 'E_INPUT_UNBOUND'
    Test-Run 'encoding' $bound '' 'E_INPUT_ENCODING' @('--input','bad.ints')
    $emit=@('emit-ir','product.cclng','--no-project','--output','product.ccir','--json')
    $null=Invoke-Isolated 'emit' $emit '' 0 'ccl.exe'
    $ir=[IO.File]::ReadAllText("$dir\product.ccir")
    $null=Invoke-Isolated 'roundtrip' @('check-ir','product.ccir','--json') '' 0 'ccl.exe'
    $bad=Invoke-Isolated 'collision' $emit '' 1 'ccl.exe'|ConvertFrom-Json
    Assert-Output $bad.diagnostic.code 'E_OUTPUT_EXISTS'
    Assert-Output ([IO.File]::ReadAllText("$dir\product.ccir")) $ir
    [IO.File]::WriteAllText("$dir\altered.ccir",$ir.Replace('ccl.core.s0.v1','invalid'))
    $bad=Invoke-Isolated 'bad-schema' @('check-ir','altered.ccir','--json') '' 1 'ccl.exe'|ConvertFrom-Json
    Assert-Output $bad.diagnostic.code 'E_IR'
    $irRun=Invoke-Isolated 'ir-not-source' @('run','product.ccir','--json') '' 1 'ccl.exe'|ConvertFrom-Json
    Assert-Output $irRun.diagnostic.code 'E_INPUT_KIND'
    [void][IO.Directory]::CreateDirectory("$dir\project\repo\.git")
    $module='project/repo/中文 空格.cclng'
    $manifest="manifest_version=1`n[source]`ndefault_locale='zh-CN'`n"
    [IO.File]::WriteAllText("$dir\project\ccl.toml",$manifest)
    [IO.File]::WriteAllText("$dir\$module","函数 主程序():`n    输出(42)`n")
    $outside=Invoke-Isolated 'repo-boundary' @('check',$module,'--json') '' 1 'ccl.exe'|ConvertFrom-Json
    Assert-Output $outside.diagnostic.code 'E_LOCALE_MISSING'
    $optIn=Invoke-Isolated 'explicit-project' @('run',$module,'--project','project','--json') '' 0 'ccl.exe'|ConvertFrom-Json
    Assert-Output ($optIn.output -join '') '42'
    [IO.File]::WriteAllText("$dir\project\repo\ccl.toml",$manifest.Replace('zh-CN','invalid'))
    $badFile=Invoke-Isolated 'bad-manifest' @('check',$module,'--json') '' 1 'ccl.exe'|ConvertFrom-Json
    Assert-Output $badFile.diagnostic.code 'E_LOCALE_UNKNOWN'
    Assert-Output ([IO.Path]::GetFileName($badFile.file)) 'ccl.toml'
    $conflict=Invoke-Isolated 'locale-conflict' @('check','zh.cclng','--locale','en','--json') '' 1 'ccl.exe'|ConvertFrom-Json
    Assert-Output $conflict.diagnostic.code 'E_LOCALE_CONFLICT'
    Assert-Output $conflict.diagnostic.span.start 13
    $bytes=[Text.Encoding]::UTF8.GetBytes("#!ccl locale=en`n")
    [IO.File]::WriteAllBytes("$dir\bad.cclng",$bytes+[byte]255)
    $invalid=Invoke-Isolated 'bad-source' @('check','bad.cclng','--json') '' 1 'ccl.exe'|ConvertFrom-Json
    Assert-Output $invalid.diagnostic.code 'E_ENCODING'
    Assert-Output $invalid.diagnostic.span.start 16
    $flags=@('--live','--state','a.json')
    $obs=$flags+'--observe'
    $q='0 1 31 3 2 4 -1 1 0 -1 1 0'
    $reading='1 2 31 3 1 -1 1 0 -1 1 0'
    Assert-Output (Invoke-Isolated 'open' $flags $q) '1 1 31 3 1 1 1 0 -1 0'
    $original=[IO.File]::ReadAllText("$dir\a.json")
    Assert-Output (Invoke-Isolated 'deny' $flags $reading) '1 4 -1 -1 -1 -1 -1 -1 -1 -1'
    Assert-Output ([IO.File]::ReadAllText("$dir\a.json")) $original
    Assert-Output (Invoke-Isolated 'mixed-sign' $obs $reading) '2 1 31 3 1 1 1 2 3 1'
    Assert-Output (Invoke-Isolated 'disagree' $obs '2 2 31 3 2 0 1 0 -1 1 0') '3 1 31 3 1 1 1 3 -1 3'
    Assert-Output (Invoke-Isolated 'withdraw' $obs '3 3 31 3 2') '4 1 31 3 1 1 1 2 3 1'
    Assert-Output (Invoke-Isolated 'stale' $obs '3 4 31 3 2') '4 3 -1 -1 -1 -1 -1 -1 -1 -1'
    $lock=[IO.File]::Open("$dir\a.json.lock",'Open','ReadWrite','None')
    try{$null=Invoke-Isolated 'locked' $obs '' 1}finally{$lock.Dispose()}
    if(!$log.calls[-1].stderr.Contains('E_LOCK')){throw 'missing lock rejection'}
    $corrupt=$original.Replace('31,3','31,4')
    [IO.File]::WriteAllText("$dir\a.json",$corrupt)
    $null=Invoke-Isolated 'corrupt' $obs '' 1
    if(!$log.calls[-1].stderr.Contains('E_STATE')){throw 'missing integrity rejection'}
    Assert-Output ([IO.File]::ReadAllText("$dir\a.json")) $corrupt
    Test-Confirmation
    [IO.File]::Copy("$root\examples\relay\start.ints","$dir\start.ints")
    $queue=@('--state','queue.ints','--relay')
    foreach($i in 1..4){
        $start=if($i -eq 1){'start.ints'}else{'-'}
        $actual=Invoke-Isolated "relay-$i" ($queue+$start)
        Assert-Output ([IO.File]::ReadAllText("$dir\queue.ints").TrimEnd()) $actual
        if(!$actual.StartsWith("312`n")){throw 'checkpoint'}
    }
    $log.passed=$true
}finally{
    $log.elapsed_ms=$watch.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 8|Set-Content "$dir\result.json" -Encoding utf8NoBOM
    Write-Output "calls=$($log.calls.Count) passed=$($log.passed) ms=$($log.elapsed_ms) details=$dir\result.json"
}
