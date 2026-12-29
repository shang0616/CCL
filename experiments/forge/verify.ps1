# Independent Windows harness. The compiler and compiled applications never invoke it.
param([Parameter(Mandatory)][string]$Bundle,[Parameter(Mandatory)][string]$Reference,
      [Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$zip=(Resolve-Path $Bundle).Path
$ref=(Resolve-Path $Reference).Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
$tree="$dir\cold path"
$bin="$tree\out"
$clock=[Diagnostics.Stopwatch]::StartNew()
$calls=[Collections.Generic.List[object]]::new()
$log=[ordered]@{platform=[Environment]::OSVersion.VersionString;zip=(Get-FileHash $zip).Hash;
  reference=(Get-FileHash $ref).Hash;files=[ordered]@{};images=[ordered]@{};passed=$false;calls=$calls;
  process_environment=@('SystemRoot','PATH=');cpu_scope='direct processes only'}
function Assert-Exact($a,$b,[string]$context){
    if([string]$a -cne [string]$b){throw "$context wanted [$b], got [$a]"}
}
function Get-Digest([byte[]]$bytes){[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes))}
function Get-Bytes([string]$s){return ,([Text.Encoding]::UTF8.GetBytes($s))}
function Get-Frame([string]$s){return ,(Get-Bytes (($s.Trim() -replace '\s+', "`n")+"`n"))}
function Invoke-Trial([string]$name,[string]$exe,[byte[]]$data,[int]$status=0,[string[]]$params=@()){
    if($clock.Elapsed.TotalSeconds -ge 110 -or $calls.Count -ge 90){throw 'verification limit'}
    $si=[Diagnostics.ProcessStartInfo]::new($exe)
    $si.UseShellExecute=$false
    $si.CreateNoWindow=$true
    $si.WorkingDirectory=$dir
    $si.Environment.Clear()
    $si.Environment['SystemRoot']=$env:SystemRoot
    $si.Environment['PATH']=''
    $si.RedirectStandardError=$si.RedirectStandardOutput=$si.RedirectStandardInput=$true
    foreach($v in $params){$si.ArgumentList.Add($v)}
    $entry=[ordered]@{case=$name;image=(Get-FileHash $exe).Hash;args=$params;stdin=(Get-Digest $data);want=$status}
    if($data.Length -lt 8000){$entry.input_text=[Text.Encoding]::UTF8.GetString($data)}
    $calls.Add($entry)
    $watch=[Diagnostics.Stopwatch]::StartNew()
    $p=[Diagnostics.Process]::Start($si)
    $buf=[IO.MemoryStream]::new()
    try{
        $read=$p.StandardOutput.BaseStream.CopyToAsync($buf)
        $err=$p.StandardError.ReadToEndAsync()
        $p.StandardInput.BaseStream.Write($data,0,$data.Length)
        $p.StandardInput.Close()
        if(!$p.WaitForExit(12000)){$p.Kill($true);$p.WaitForExit();throw "timeout $name"}
        $read.Wait()
        $entry.stderr=$err.Result
        $entry.exit=$p.ExitCode
        $entry.wall_ms=$watch.ElapsedMilliseconds
        $entry.cpu_ms=$p.TotalProcessorTime.TotalMilliseconds
        $entry.peak_ws=$p.PeakWorkingSet64
        $script:result=$buf.ToArray()
        $entry.size=$script:result.Length
        $entry.stdout=Get-Digest $script:result
        if($entry.size -lt 20000 -and ($entry.size -lt 2 -or $script:result[0] -ne 77 -or $script:result[1] -ne 90)){
            $entry.text=[Text.Encoding]::UTF8.GetString($script:result)
        }
        Assert-Exact $entry.exit $status "$name exit"
        if($status){Assert-Exact $entry.size 0 "$name partial output"}
    }finally{$buf.Dispose();$p.Dispose()}
}
function New-Image($name,$tool,[byte[]]$src){
    Invoke-Trial "compile-$name" $tool $src
    Assert-Exact ([BitConverter]::ToUInt16($result,0)) 23117 $name
    [IO.File]::WriteAllBytes("$dir\$name.exe",$result)
}
function Compare-Run($name,$app,$source,[byte[]]$data){
    [IO.File]::WriteAllBytes("$dir\ref.ints",$data)
    Invoke-Trial "reference-$name" $ref @() 0 @('run',$source,'--locale','en','--no-project','--input','ref.ints','--json','--steps','10000000')
    $old=([Text.Encoding]::UTF8.GetString($result)|ConvertFrom-Json)
    if($old.fault -or $old.diagnostic -or $old.output.Count -lt 1){throw "$name invalid reference"}
    Invoke-Trial $name $app $data
    Assert-Exact ([Text.Encoding]::UTF8.GetString($result)) (($old.output -join "`n")+"`n") "$name vs S0"
}
function Test-Images {
    foreach($file in Get-ChildItem $bin -Filter '*.exe'){
        $b=[IO.File]::ReadAllBytes($file.FullName)
        $pe=[BitConverter]::ToUInt32($b,60)
        Assert-Exact ([BitConverter]::ToUInt32($b,$pe)) 17744 'PE'
        Assert-Exact ([BitConverter]::ToUInt16($b,$pe+4)) 34404 'AMD64'
        Assert-Exact ([BitConverter]::ToUInt16($b,$pe+6)) 2 'sections'
        $opt=$pe+24
        $hdr=$opt+[BitConverter]::ToUInt16($b,$pe+20)
        Assert-Exact ([BitConverter]::ToUInt16($b,$opt)) 523 'PE32+'
        Assert-Exact ([BitConverter]::ToUInt32($b,$hdr+36)) 1610612768 'RX'
        Assert-Exact ([BitConverter]::ToUInt32($b,$hdr+76)) 3221225536 'RW'
        $data=[BitConverter]::ToUInt32($b,$hdr+52)
        Assert-Exact $data (4096*(1+[Math]::Ceiling([BitConverter]::ToUInt32($b,$hdr+8)/4096))) 'layout'
        $base=[BitConverter]::ToUInt32($b,$hdr+60)
        function Resolve-Offset([long]$rva){return $base+$rva-$data}
        function Read-Name([int]$offset){
            $end=[Array]::IndexOf($b,[byte]0,$offset)
            [Text.Encoding]::ASCII.GetString($b,$offset,$end-$offset)
        }
        $imports=Resolve-Offset ([BitConverter]::ToUInt32($b,$opt+120))
        $modules=@()
        $funcs=@()
        for($p=$imports;[BitConverter]::ToUInt32($b,$p+12);$p+=20){
            $modules+=Read-Name (Resolve-Offset ([BitConverter]::ToUInt32($b,$p+12)))
            $thunks=Resolve-Offset ([BitConverter]::ToUInt32($b,$p+16))
            for($j=$thunks;[BitConverter]::ToUInt64($b,$j);$j+=8){
                $funcs+=Read-Name ((Resolve-Offset ([BitConverter]::ToUInt64($b,$j)))+2)
            }
        }
        Assert-Exact ($modules -join ',') 'KERNEL32.dll' $file.Name
        Assert-Exact ($funcs -join ',') 'GetStdHandle,ReadFile,WriteFile,ExitProcess,GetLastError' $file.Name
        $log.images[$file.Name]=@{size=$b.Length;hash=(Get-Digest $b);dll=$modules;imports=$funcs;data_rva=$data}
    }
}
try{
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$tree)
    foreach($file in Get-ChildItem $tree -Recurse -File){
        $path=[IO.Path]::GetRelativePath($tree,$file.FullName).Replace('\','/')
        $log.files[$path]=(Get-FileHash $file.FullName).Hash
        if($path -eq 'forge.exe'){continue}
        if($file.Extension -notin '.ints','.cclng','.cmd','.cut','.txt'){throw 'unexpected file'}
        Assert-Exact $log.files[$path] (Get-FileHash "$root\$path").Hash $path
    }
    $seed=$log.files['forge.exe']
    Assert-Exact $seed '990798D2296DF71A5CBF3B0AACA10D872AB0701FEB18A0127E6062DA2D4199EC' 'root'
    Assert-Exact $log.reference '9561A24E34B2CA4E1CBAF6487CEE3B2B583EF3B403A1AB3D954A066A64A7C655' 'reference'
    Invoke-Trial 'cold' "$env:SystemRoot\System32\cmd.exe" @() 0 @('/d','/c','call','.\cold path\forge\rebuild.cmd','.\cold path\forge.exe','.\cold path\out')
    Test-Images
    Assert-Exact $log.images.Count 9 'application count'
    foreach($image in 'first.exe','forge.exe'){Assert-Exact $log.images[$image].hash $seed $image}
    $cc="$bin\forge.exe"
    $src=[IO.File]::ReadAllText("$tree\forge\compiler.cclng")
    $mark='    if x>=-2147483648 and x<=2147483647:'
    $variant=$src.Replace($mark,"    if x>=-128 and x<=127:`n        byte(mut w,106)`n        raw(mut w,x,1)`n        return`n$mark")
    [IO.File]::WriteAllText("$dir\variant.cclng",$variant)
    New-Image A $cc (Get-Bytes $variant)
    New-Image B "$dir\A.exe" (Get-Bytes $variant)
    New-Image C "$dir\B.exe" (Get-Bytes $variant)
    New-Image D "$dir\C.exe" (Get-Bytes $src)
    New-Image restored "$dir\D.exe" (Get-Bytes $src)
    $ids=@('A','B','C','D','restored'|ForEach-Object {(Get-FileHash "$dir\$_.exe").Hash})
    if(($ids|Sort-Object -Unique).Count -ne 4){throw 'change did not discriminate'}
    Assert-Exact $ids[1] $ids[2] 'new fixed point'
    Assert-Exact $ids[4] $seed 'restored compiler'
    $relay="$tree\examples\relay\main.cclng"
    New-Image changed-relay "$dir\C.exe" ([IO.File]::ReadAllBytes($relay))
    if((Get-Digest $result) -eq $log.images['relay.exe'].hash){throw 'no intervention on target'}
    $frame=[IO.File]::ReadAllBytes("$tree\examples\relay\start.ints")
    for($i=1;$i -le 4;$i++){
        Compare-Run "relay-$i" "$bin\relay.exe" $relay $frame
        $wanted=(Get-FileHash "$root\docs\evidence\relay\direct-01\$i.ints").Hash
        Assert-Exact (Get-Digest $result) $wanted "archived-$i"
        Invoke-Trial "variant-relay-$i" "$dir\changed-relay.exe" $frame
        Assert-Exact (Get-Digest $result) $wanted "alternate-$i"
        $frame=$result
    }
    Compare-Run 'desk-edit' "$bin\desk.exe" "$bin\desk.cclng" (Get-Frame '6 1 124 88 88')
    Assert-Exact (Get-Digest $result) (Get-Digest (Get-Frame '2 124 88 89')) 'edited'
    Compare-Run 'desk-add' "$bin\desk.exe" "$bin\desk.cclng" (Get-Frame '5 1 2 1 0 2 0 2 0 1')
    $open='0 1 9 1 1 4 1 2 3 4 5 17'
    $obs='1 2 9 1 1 1 2 3 4 5 17'
    Compare-Run 'live-open' "$bin\live.exe" "$bin\live.cclng" (Get-Frame "0 0 $open")
    $state=([Text.Encoding]::ASCII.GetString($result).Trim().Split("`n"))[10..100]
    Compare-Run 'live-late' "$bin\live.exe" "$bin\live.cclng" (Get-Frame "$($state.Count) $state 1 $obs")
    $cases=@(
        @($open,'1 1 9 1 7 1 7 0 -1 0'),
        @($obs,'2 1 9 1 7 1 7 2 17 1'),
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
    function Read-Words([byte[]]$raw){[Text.Encoding]::ASCII.GetString($raw).Trim().Replace("`n",' ')}
    function Test-Reply($name,$mode,$prefix,$question,$expected){
        $len=$question.Split(' ').Count
        Invoke-Trial $name "$bin\$mode.exe" (Get-Frame "$prefix $len $question")
        $parts=(Read-Words $result).Split(' ')
        Assert-Exact ($parts[0..10] -join ' ') "1 $expected" $name
        Assert-Exact $parts[11] ($parts.Count-12) "$name state length"
        return $parts[11..($parts.Count-1)] -join ' '
    }
    $packet='0 0'
    $whole='0 0'
    $replies=""+$cases.Count
    for($i=0;$i -lt $cases.Count;$i++){
        $q,$expect=$cases[$i]
        $whole+=" $($q.Split(' ').Count) $q"
        $replies+=" $expect"
        $checkpoint=Test-Reply "restart-$i" observe $packet $q $expect
        $packet=Read-Words $result
        if($i -eq 0){$first=$packet;$one=$checkpoint}
        if($i -eq 1){$second=$packet;$two=$checkpoint}
    }
    Compare-Run 'continuous' "$bin\observe.exe" "$bin\observe.cclng" (Get-Frame $whole)
    Assert-Exact (Read-Words $result) "$replies $checkpoint" 'batch vs restarts'
    Invoke-Trial 'demo' "$bin\observe.exe" ([IO.File]::ReadAllBytes("$tree\forge\demo\open.ints")+[IO.File]::ReadAllBytes("$tree\forge\demo\late.ints"))
    Assert-Exact (Read-Words $result) "2 $($cases[0][1]) $($cases[1][1]) $two" 'demo'
    Assert-Exact (Test-Reply 'reopen' view '0 0' $open $cases[0][1]) $one 'open'
    Assert-Exact (Test-Reply 'denied' view $first $obs '1 4 -1 -1 -1 -1 -1 -1 -1 -1') $one 'immutable'
    Assert-Exact (Test-Reply 'revoke-denied' view $second '2 3 9 1 1' '2 4 -1 -1 -1 -1 -1 -1 -1 -1') $two 'immutable'
    Assert-Exact (Test-Reply 'forged-display' view $second.Replace('17 1 26','66 2 26') '2 0 9 1' '2 0 9 1 7 1 7 2 17 1') $two 'display'
    [void](Test-Reply 'rollback' observe $first '1 2 9 1 1 1 2 3 4 5 7' '2 1 9 1 7 1 7 1 7 1')
    [void](Test-Reply 'same-value' observe $second '2 2 9 1 2 1 2 3 4 5 17' '3 1 9 1 7 1 7 2 17 3')
    [void](Test-Reply 'survivor' observe (Read-Words $result) '3 3 9 1 1' '4 1 9 1 7 1 7 2 17 2')
    [void](Test-Reply 'other-domain' view $second '2 1 31 3 2 4 -1 1 0 -1 1 0' '3 1 31 3 1 1 1 0 -1 0')
    [void](Test-Reply 'unrelated' view (Read-Words $result) '3 0 9 1' '3 0 9 1 7 1 7 2 17 1')
    $fake='420 1 1 3 9 1 1 0 0 0 0 0 0 0'
    $checksum=0L
    foreach($v in $fake.Split(' ')){$checksum=($checksum*257+[long]$v+2)%1000000007}
    Invoke-Trial 'impossible-history' "$bin\observe.exe" (Get-Frame "0 15 $fake $checksum 4 1 0 9 1") 2
    Invoke-Trial 'bad-checksum' "$bin\view.exe" (Get-Frame ($first -replace ' \d+$',' 0')) 2
    Invoke-Trial 'truncated' "$bin\observe.exe" (Get-Frame "0 0 12 $open 11 1 2 9") 2
    Invoke-Trial 'too-many' "$bin\view.exe" (Get-Frame ("0 0 12 $open"+(' 4 1 0 9 1'*320))) 2
    Invoke-Trial 'join-missing' "$bin\join.exe" (Get-Bytes "fn main():`n    print(1)`n#cut empty`n") 2
    $invalid=@{
        'borrow'="var a = 0..2`n    set(mut a,0,len(a))"
        'unbound'='print(unknown)'
        'wrong-type'='print(1+false)'
        'immutable'="let a = 0..1`n    set(mut a,0,1)"
        'syntax'='if true:'
        'bad-return'='return 1'
    }
    foreach($key in $invalid.Keys|Sort-Object){
        Invoke-Trial "reject-$key" $cc (Get-Bytes "fn main():`n    $($invalid[$key])`n") 2
    }
    Invoke-Trial 'overlap' $cc (Get-Bytes "fn f(a: Array<I64>, mut b: Array<I64>):`n    print(len(a))`nfn main():`n    var a = 0..1`n    f(a,mut a)`n") 2
    $probe=@'
fn fact(n: I64) -> I64:
    if n<2:
        return 1
    return n*fact(n-1)
fn main():
    let d = read_ints()
    var a = 0..2
    set(mut a,0,fact(d[0]))
    if d[0]>0 or 1/0==0:
        print(a[0])
    print(d[1])
    print(d[2])
    print(-53/7)
    print(-53%7)
'@
    New-Image probe $cc (Get-Bytes $probe)
    Invoke-Trial 'edges' "$dir\probe.exe" (Get-Frame '6 -9223372036854775808 9223372036854775807')
    Assert-Exact (Read-Words $result) '720 -9223372036854775808 9223372036854775807 -7 -4' 'edges'
    Invoke-Trial 'bad-input' "$dir\probe.exe" (Get-Frame '6 9223372036854775808 1') 1
    $faults=@('print(1/0)','print(9223372036854775807+1)',"let a = 0..2`n    print(a[2])",'main()',
        "let a = 0..3145728`n    print(len(a))","for i in 0..524289:`n        print(1)","while true:`n        let a = 1")
    for($i=0;$i -lt $faults.Count;$i++){
        $status=$i+2
        New-Image "fault$status" $cc (Get-Bytes "fn main():`n    print(9)`n    $($faults[$i])`n")
        Invoke-Trial "abort-$status" "$dir\fault$status.exe" @() $status
    }
    $log.passed=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{
    $log.wall_ms=$clock.ElapsedMilliseconds
    $log|ConvertTo-Json -Depth 10|Set-Content "$dir\result.json" -Encoding utf8NoBOM
    Write-Output "passed=$($log.passed) direct_calls=$($calls.Count) wall_ms=$($log.wall_ms)"
}
