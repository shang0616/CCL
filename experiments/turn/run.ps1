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
    $psi=[Diagnostics.ProcessStartInfo]::new("$ready\turn.exe")
    $psi.WorkingDirectory=$ready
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
    if($data[-1] -ne 10){$proc.StandardInput.Close()}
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
    # Check direct cold construction against the original T02 stream compiler.
    $legacy=Get-Content docs/evidence/turn/t02/result.json -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition ($log.calls.emit.stdout_sha -eq $legacy.calls.emit.stdout_sha) 'changed interaction'
    $cross=Join-Program bridge @('forge/compiler.cclng','forge/main.cut','native/port.cclng','turn/kit.cclng')
    $bridge=Invoke-Native "$kit\forge.exe" $out cross $cross binary
    [IO.File]::WriteAllBytes("$out\bridge.exe",$bridge)
    $log.bridge=Test-Image "$out\bridge.exe" $false
    $assembly=Join-Program builder @('forge/compiler.cclng','forge/main.cut','native/port.cclng','native/make.cclng','turn/part.cut','turn/stream.cclng','forge/main.cut','turn/kit.cclng','forge/main.cut','turn/build.cclng')
    $start=Invoke-Native "$out\bridge.exe" $out bootstrap $assembly binary
    $stage="$out\source"
    $names=@('forge\compiler.cclng','native\port.cclng','native\make.cclng','turn\stream.cclng','turn\kit.cclng','turn\build.cclng','examples\sensebook\main.cclng','examples\chuzhi\desk.cclng','turn\desk.cclng')
    $log.sources=[ordered]@{}
    foreach($name in $names){
        Copy-Input $homeDir $stage $name
        $log.sources[$name.Replace('\','/')]=Get-Identity $name
    }
    Copy-Input $homeDir $stage 'turn\使用说明.txt' '使用说明.txt'
    [IO.File]::WriteAllBytes("$stage\start.exe",$start)
    $log.root=Test-Image "$stage\start.exe" $true
    $archive="$out\CCL-Turn-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($stage,$archive)
    $log.archive=Get-Identity $archive
    $ready="$out\ready"
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,$ready)
    $null=Invoke-Native "$ready\start.exe" $ready ready
    $log.files=[ordered]@{}
    foreach($file in 'build.exe','turn.exe','forge.exe'){$log.files[$file]=Get-Identity "$ready\$file"}
    Confirm-Condition ($log.files['build.exe'] -eq $log.root.sha -and $log.files['turn.exe'] -eq $legacy.calls.emit.stdout_sha -and $log.files['forge.exe'] -eq $products['forge.exe'].sha) 'native closure'
    $null=Invoke-Native "$ready\build.exe" $ready rebuild
    foreach($f in $log.files.Keys){Confirm-Condition ((Get-Identity "$ready\$f") -eq $log.files[$f]) 'recheck'}
    Invoke-Chat first {
        Send-Turn '原文 X甲X|X乙X' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Send-Turn '记住 右边最近' '^已登记 依据#1 预览 X甲X\|Y乙X 确认 [a-f0-9]{16}$'
        Send-Turn '查看' '^原文 X甲X\|X乙X$'
        Send-Turn "确认 $ticket" '^已修改 X甲X\|Y乙X$'
        Send-Turn "确认 $ticket" '^确认失效$'
        Send-Turn '把青羽 X 改成 Y' '^依据#1 预览 X甲X\|Y乙Y 确认 '
    }
    $prev=$ticket
    Invoke-Chat scope {
        Send-Turn '原文 X甲X|X乙X' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Send-Turn '第2个' '^预览 X甲Y\|X乙X 确认 '
        Send-Turn "确认 $prev" '^确认失效$'
        Send-Turn '查看' '^原文 X甲X\|X乙X$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Send-Turn '记住 右边最近' '^已登记 依据#1 预览 X甲X\|Y乙X 确认 '
        $first=$ticket
        Send-Turn '记住 左边最近' '^已登记 依据#1#2 依据冲突$'
        Send-Turn "确认 $first" '^确认失效$'
        Send-Turn '把青羽 X 改为 Y' '^依据#1#2 依据冲突$'
        Send-Turn '撤回 #2' '^已登记 依据#1 预览 X甲X\|Y乙X 确认 '
        Send-Turn '恢复 #2' '^已登记 依据#1#2 依据冲突$'
        Send-Turn '更正 右边最外' '^已登记 依据#7 预览 X甲X\|X乙Y 确认 '
        $outdated=$ticket
        Send-Turn '约定版本 2' '^已切换版本$'
        Send-Turn "确认 $outdated" '^确认失效$'
        Send-Turn '把青羽 X 改成 Y' '^依据无 仍有歧义$'
        Send-Turn '撤回 #7' '^拒绝登记$'
        Send-Turn '约定版本 1' '^已切换版本$'
        Send-Turn '说话人 小林' '^已切换说话人$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Send-Turn '记住 左边最近' '^已登记 依据#8 预览 X甲Y\|X乙X 确认 '
        Send-Turn '说话人 访客' '^已切换说话人$'
        Send-Turn '把青羽 X 改为 Y' '^依据#7 预览 X甲X\|X乙Y 确认 '
        Send-Turn '原文 X甲X乙X柳X' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据#7 预览 X甲X乙X柳Y 确认 '
        Send-Turn '说话人 小林' '^已切换说话人$'
        Send-Turn '把青羽 X 改为 Y' '^依据#8 预览 X甲X乙Y柳X 确认 '
        Send-Turn '取消' '^已取消$'
        Send-Turn "确认 $ticket" '^确认失效$'
        Send-Turn '查看' '^原文 X甲X乙X柳X$'
    }
    Invoke-Chat bytes {
        Send-Turn "原文 🧭X|X`r" '^已载入$'
        Send-Turn '把鹤 X 改成 Y' '^依据无 仍有歧义$'
        Send-Turn '本次 第1个' '^预览 🧭Y\|X 确认 '
        Send-Turn ([byte[]](0xc0,0x80,10)) '^无效输入$'
        Send-Turn "确认 $ticket" '^确认失效$'
        Send-Turn ([byte[]](0xed,0xa0,0x80,10)) '^无效输入$'
        Send-Turn ([byte[]](0xf4,0x90,0x80,0x80,10)) '^无效输入$'
        Send-Turn ([byte[]](0xf0,0x90,10)) '^无效输入$'
        Send-Turn ("确认 "+[char]0x202e) '^无效输入$'
        Send-Turn ('原文 '+('X'*97)+'|') '^原文无效$'
        Send-Turn ('原文 '+('甲'*240)+'|X') '^原文无效$'
        Send-Turn '原文 XX|X柳X' '^原文无效$'
        Send-Turn '查看' '^原文 🧭X\|X$'
        Send-Turn '把鹤 X 改成 Y' '^依据无 仍有歧义$'
        Send-Turn '右边最近' '^预览 🧭X\|Y 确认 '
        Send-Turn "确认 $ticket " '^确认失效$'
        Send-Turn "确认 $ticket" '^确认失效$'
        Send-Turn '查看' '^原文 🧭X\|X$'
        Send-Turn '退出' $null
    }
    Invoke-Chat truncated {Send-Turn ($utf8.GetBytes('原文 X|')) $null} 1
    Invoke-Chat oversize {Send-Turn ('X'*1601) $null} 1
    Invoke-Chat limits {
        Send-Turn '原文 X|X' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        foreach($i in 1..64){Send-Turn '记住 左边最近' '^已登记 .* 预览 Y\|X 确认 '}
        Send-Turn '更正 右边最外' '^拒绝登记$'
        Send-Turn '历史' '^依据#1#2.*#63#64$'
        foreach($i in 69..128){Send-Turn '查看' '^原文 X\|X$'}
    }
    # Compare the original numeric kernel with the same action sequence.
    $rows=@()
    $plans=@(
        @{request='0 0 0';step=1;choice=-1},
        @{request='2 1 3';step=6;choice=2},
        @{request='2 1 0';step=7;choice=-2},
        @{request='4 0 2';step=10;choice=2},
        @{request='5 0 2';step=11;choice=-2},
        @{request='3 1 5';step=12;choice=3}
    )
    foreach($plan in $plans){
        $step=$plan.step
        $frame=@(5,1,2,1,2,2,($rows.Count/7))+$rows+$plan.request.Split(' ')
        $data=[Text.Encoding]::ASCII.GetBytes(($frame -join "`n")+"`n")
        $null=Invoke-Native "$kit\desk.exe" $kit "old-$step" $data
        $words=[int[]]$log.calls["old-$step"].stdout.Trim().Split("`n")
        $end=2+7*$words[1]
        if($end -gt 2){$rows+=$words[2..($end-1)]}
        $active=if($words[$end]){'#'+($words[($end+1)..($end+$words[$end])] -join '#')}else{'无'}
        $choice=$words[$end+1+$words[$end]]
        $msg=$log.dialogues.scope.steps[$step].reply
        Confirm-Condition ($words[0] -eq 0 -and $msg.Contains("依据$active ") -and $choice -eq $plan.choice) "old $step"
    }
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
