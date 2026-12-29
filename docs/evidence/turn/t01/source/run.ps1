param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot/../direct/audit.ps1"
Confirm-Condition ($Run -cmatch '^t[0-9]{2}$') 'run name'
$out="$homeDir\target\turn\$Run";$ev="$homeDir\docs\evidence\turn\$Run"
Confirm-Condition (!(Test-Path $out) -and !(Test-Path $ev)) 'new run required'
$used=0;$spent=0;$builds=0
foreach($old in Get-ChildItem docs/evidence/turn/*/result.json -ErrorAction SilentlyContinue){
    $r=Get-Content -LiteralPath $old.FullName -Raw|ConvertFrom-Json -AsHashtable
    $used+=$r.calls.Count+$r.dialogues.Count;$spent+=$r.wall_ms
}
Confirm-Condition ($used -le 70 -and $spent -lt 120000) 'budget'
$log=[ordered]@{run=$Run;os=[Environment]::OSVersion.VersionString;path='';calls=[ordered]@{};dialogues=[ordered]@{};ok=$false}
New-Folder $out;New-Folder $ev
foreach($file in Get-ChildItem experiments/turn/*,turn/* -File){Copy-Input $file.DirectoryName "$ev/source" $file.Name}
$kit="$out\cold"
$utf8=[Text.UTF8Encoding]::new($false,$true)
function Join-Program($tag,$files){
    $buf=[IO.MemoryStream]::new()
    foreach($f in $files){$buf.Write([IO.File]::ReadAllBytes("$homeDir\$f"))}
    $src=Invoke-Native "$kit\join.exe" $out $tag $buf.ToArray() binary
    [IO.File]::WriteAllBytes("$out\$tag.cclng",$src)
    return ,$src
}
function Confirm-Streams([byte[]]$b){
    $start=$b.Length-4096
    function Read-U32($n){[BitConverter]::ToUInt32($b,$n)}
    function Read-Name($n){[Text.Encoding]::ASCII.GetString($b,$n,[Array]::IndexOf($b,[byte]0,$n)-$n)}
    $off=(Read-U32 444)-$start
    Confirm-Condition ((Read-U32 128) -eq 17744 -and (Read-U32 272) -eq $off+$start -and (Read-U32 276) -eq 60) 'pe'
    $imports=@()
    foreach($d in 0,20){
        $dll=Read-Name ((Read-U32 ($start+$d+12))-$off)
        $list=(Read-U32 ($start+$d))-$off
        $iat=(Read-U32 ($start+$d+16))-$off
        foreach($i in 0..6){
            $v=[BitConverter]::ToInt64($b,($list+$i*8))
            Confirm-Condition ($v -eq [BitConverter]::ToInt64($b,($iat+$i*8))) 'iat'
            if(!$v){break}
            $imports+=$dll+'/'+(Read-Name ($v-$off+2))
        }
    }
    $log.imports=$imports
    $expected=@($apiNames[0..4]|ForEach-Object{"KERNEL32.dll/$_"})+@('bcrypt.dll/BCryptGenRandom')
    Confirm-Condition (($imports -join '|') -ceq ($expected -join '|') -and !(Read-U32 ($start+40))) 'imports'
}
function Invoke-Chat($name,[scriptblock]$action,$expected=0){
    $psi=[Diagnostics.ProcessStartInfo]::new("$out\turn.exe")
    $psi.WorkingDirectory=$out
    $psi.Environment.Clear();$psi.Environment['SystemRoot']=$env:SystemRoot;$psi.Environment['PATH']=''
    $psi.CreateNoWindow=$true;$psi.UseShellExecute=$false
    $psi.StandardOutputEncoding=$utf8
    $psi.RedirectStandardOutput=$true;$psi.RedirectStandardInput=$true;$psi.RedirectStandardError=$true
    $rec=[ordered]@{steps=[Collections.Generic.List[object]]::new()}
    $log.dialogues[$name]=$rec
    $clock=[Diagnostics.Stopwatch]::StartNew()
    $proc=[Diagnostics.Process]::Start($psi)
    try{
        $rec.greeting=Read-Reply
        Confirm-Condition ($rec.greeting -ceq '就绪') 'greeting'
        & $action
        $proc.StandardInput.Close()
        $rec.extra=$proc.StandardOutput.ReadToEndAsync().WaitAsync([TimeSpan]::FromSeconds(3)).Result
        Confirm-Condition ($proc.WaitForExit(3000) -and $proc.ExitCode -eq $expected -and !$rec.extra) $name
    }finally{
        if(!$proc.HasExited){$proc.Kill();$proc.WaitForExit();$rec.interrupted=$true}
        $rec.exit=$proc.ExitCode;$rec.error=$proc.StandardError.ReadToEnd();$rec.cpu_ms=$proc.TotalProcessorTime.TotalMilliseconds
        $rec.wall_ms=$clock.ElapsedMilliseconds
        $proc.Dispose()
    }
}
function Read-Reply {
    $task=$proc.StandardOutput.ReadLineAsync()
    Confirm-Condition ($task.Wait(3000)) 'read timeout'
    return $task.Result
}
function Send-Turn($line,$pattern){
    [byte[]]$data=if($line -is [byte[]]){$line}else{$utf8.GetBytes("$line`n")}
    $step=[ordered]@{bytes=[Convert]::ToBase64String($data);expect=$pattern}
    if($line -is [string]){$step.text=$line}
    $rec.steps.Add($step)
    $proc.StandardInput.BaseStream.Write($data)
    $proc.StandardInput.BaseStream.Flush()
    $step.reply=Read-Reply
    if($null -eq $pattern){Confirm-Condition ($null -eq $step.reply) 'unexpected reply';return}
    Confirm-Condition ($step.reply -cmatch $pattern) "$line -> $($step.reply) expected $pattern"
    if($step.reply -cmatch ' 确认 ([0-9a-f]{16})$'){$script:ticket=$Matches[1]}
}
try{
    $zip="$homeDir\docs\evidence\direct\v01\CCL-Direct-1.zip"
    $log.zip=Get-Identity $zip
    Confirm-Condition ($log.zip -eq 'B56FA4A070FFA8AC07E92B7F6538401F780E28AB1A46749E7872E5F235AAB5B4') 'kit'
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$kit)
    $null=Invoke-Native "$kit\start.exe" $kit cold
    $products=Get-Products $kit
    $compiler=Join-Program generator @('forge/compiler.cclng','forge/main.cut','native/port.cclng','turn/stream.cclng')
    $binary=Invoke-Native "$kit\forge.exe" $out compile $compiler binary
    [IO.File]::WriteAllBytes("$out\stream.exe",$binary)
    $log.stream=Test-Image "$out\stream.exe" $false
    $program=Join-Program application @('examples/sensebook/main.cclng','turn/scope.cut','examples/chuzhi/desk.cclng','turn/desk.cclng')
    $bytes=Invoke-Native "$out\stream.exe" $out emit $program binary
    Confirm-Streams $bytes
    [IO.File]::WriteAllBytes("$out\turn.exe",$bytes)
    Invoke-Chat first {
        Send-Turn '原文 X甲X|X乙X' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Send-Turn '记住 右边最近' '^已登记 依据#1 预览 X甲X\|Y乙X 确认 [a-f0-9]{16}$'
        Send-Turn '查看' '^原文 X甲X\|X乙X$'
        Send-Turn "确认 $ticket" '^已修改 X甲X\|Y乙X$'
        Send-Turn "确认 $ticket" '^确认失效$'
        Send-Turn '把青羽 X 改成 Y' '^依据#1 预览 X甲X\|Y乙Y 确认 '
    }
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
