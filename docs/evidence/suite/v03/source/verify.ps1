param([Parameter(Mandatory)][string]$Run,[string]$Build='b02')
. "$PSScriptRoot\support.ps1"
Open-Suite $Run 45 2

function Invoke-Session($name,[scriptblock]$action,$area=$ready,$exe='keep.exe',$expected=0){
    $psi=[Diagnostics.ProcessStartInfo]::new("$ready\$exe")
    $psi.WorkingDirectory=$area
    $psi.Environment.Clear();$psi.Environment['SystemRoot']=$env:SystemRoot;$psi.Environment['PATH']=''
    $psi.CreateNoWindow=$true;$psi.UseShellExecute=$false
    $psi.StandardOutputEncoding=$utf8;$psi.StandardInputEncoding=$utf8
    $psi.RedirectStandardOutput=$true;$psi.RedirectStandardInput=$true;$psi.RedirectStandardError=$true
    $rec=[ordered]@{program=$exe;steps=[Collections.Generic.List[object]]::new()}
    $log.dialogues[$name]=$rec
    $clock=[Diagnostics.Stopwatch]::StartNew()
    $proc=[Diagnostics.Process]::Start($psi)
    try{
        $rec.greeting=Read-Reply
        Confirm-Condition ($rec.greeting -ceq '就绪') 'greeting'
        & $action
        $proc.StandardInput.Close()
        $rec.extra=$proc.StandardOutput.ReadToEndAsync().WaitAsync([TimeSpan]::FromSeconds(3)).Result
        Confirm-Condition ($proc.WaitForExit(3000) -and $proc.ExitCode -eq $expected -and !$rec.extra) "$name $($proc.ExitCode)"
    }finally{
        if(!$proc.HasExited){$proc.Kill();$proc.WaitForExit();$rec.interrupted=$true}
        $rec.exit=$proc.ExitCode;$rec.error=$proc.StandardError.ReadToEnd();$rec.cpu_ms=$proc.TotalProcessorTime.TotalMilliseconds
        $rec.wall_ms=$clock.ElapsedMilliseconds
        $proc.Dispose()
    }
}
function Read-Reply {
    $task=$proc.StandardOutput.ReadLineAsync()
    Confirm-Condition ($task.Wait(5000)) 'read timeout'
    return $task.Result
}
function Send-Turn($line,$pattern){
    $step=[ordered]@{text=$line;expect=$pattern}
    $rec.steps.Add($step)
    $proc.StandardInput.WriteLine($line)
    $proc.StandardInput.Flush()
    $step.reply=Read-Reply
    if($null -eq $pattern){Confirm-Condition ($null -eq $step.reply) 'unexpected reply';return}
    Confirm-Condition ($step.reply -cmatch $pattern) "$line -> $($step.reply) expected $pattern"
    if($step.reply -cmatch ' 确认 ([0-9a-f]{16})$'){$script:ticket=$Matches[1]}
}
function Read-Profile($path){
    $data=[ordered]@{}
    foreach($f in Get-ChildItem "$path\p" -File|Sort-Object Name){
        $data[$f.Name]=[Convert]::ToBase64String([IO.File]::ReadAllBytes($f.FullName))
    }
    return $data
}
function Get-Frames($path){
    return [byte[]]$utf8.GetBytes([IO.File]::ReadAllText($path))
}
function New-Case($name,$slots){
    $path="$out\$name"
    foreach($k in $slots){Copy-Input $ready $path ('p\{0:d3}' -f $k)}
    return $path
}
function Test-Source{
    $work="$out\fresh"
    Copy-Input $ready $work 'suite\sample.cclng' 'program.cclng'
    $null=Invoke-Native "$ready\compile.exe" $work 'compile-file'
    $log.program=Test-Image "$work\program.exe" $false
    $other=Invoke-Native "$ready\forge.exe" $work 'same-source' (Get-Frames "$work\program.cclng") binary
    Confirm-Condition ($log.program.sha -eq (Get-Digest $other)) 'cross product'
    $null=Invoke-Native "$ready\compile.exe" $work 'no-overwrite' @() text @(2)
    Confirm-Condition ((Get-Identity "$work\program.exe") -eq $log.program.sha) 'clobber'
    foreach($item in '3 1 2 3 -2 0 1','9','-1 -1 -1','0 -2 0 4 6 7','-7 -4 0 23 1 2 3 4','9223372036854775807 -9223372036854775808 0'){
        $values=[long[]]$item.Split(' ')
        $best=0;$first=-1
        foreach($i in 0..($values.Length-1)){
            $end=$i
            while($end+1 -lt $values.Length -and $values[$end+1] -gt $values[$end]){$end++}
            if($best -lt 1+$end-$i){$first=$i;$best=1+$end-$i}
        }
        $tag="task-$($log.calls.Count)"
        $null=Invoke-Native "$work\program.exe" $work $tag ($utf8.GetBytes(($values -join "`n")+"`n"))
        Confirm-Condition ($log.calls[$tag].stdout -ceq "$best`n$first`n") $item
    }
    $bad="$out\reserved"
    New-Folder $bad
    # No file capability in a file-compiled pure program.
    [IO.File]::WriteAllText("$bad\program.cclng","fn main():`n    var a = 0..8`n    print(slotio(2,1,mut a,0))`n")
    $null=Invoke-Native "$ready\compile.exe" $bad unavailable @() text @(2)
    Confirm-Condition (!(Test-Path "$bad\program.exe")) 'effect leakage'
}
try{
    $log.build=$Build
    $b=Get-Content "docs/evidence/suite/$Build/result.json" -Raw|ConvertFrom-Json -AsHashtable
    $zip="$homeDir\target\suite\$Build\CCL-Suite-1.zip"
    if(!(Test-Path $zip)){$zip="$homeDir\docs\evidence\suite\$Build\CCL-Suite-1.zip"}
    $log.archive=Get-Identity $zip
    Confirm-Condition ($b.ok -and $log.archive -eq $b.archive) 'seed'
    $ready="$out\ready"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$ready)
    $null=Invoke-Native "$ready\start.exe" $ready first
    $log.products=Test-Tools $ready
    $second="$out\generation2"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$second)
    $null=Invoke-Native "$ready\build.exe" $second second
    $log.second=Test-Tools $second
    foreach($f in $files[21..31]){
        Confirm-Condition ($b.products[$f].sha -eq $log.products[$f].sha -and $log.second[$f].sha -eq $log.products[$f].sha) $f
    }
    Test-Source
    $log.initial=Get-Inventory $ready
    Invoke-Session teach {
        Send-Turn '原文 X保密甲X|X乙X' '^已载入$'
        Send-Turn '把青羽 X 改成 Y' '^依据无 仍有歧义$'
        Send-Turn '记住 第2个' '^已登记 依据#1 预览 X保密甲Y\|X乙X 确认 '
        Send-Turn '记住 左边最近' '^已登记 依据#1#2 预览 X保密甲Y\|X乙X 确认 '
    }
    $former=$ticket
    Invoke-Session recovered {
        Send-Turn '查看' '^原文 $'
        Send-Turn "确认 $former" '^确认失效$'
        Send-Turn '原文 XXX|X' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据#1#2 预览 XXY\|X 确认 '
        Send-Turn '撤回 #1' '^已登记 依据#2 预览 XXY\|X 确认 '
        Send-Turn '恢复 #1' '^已登记 依据#1#2 预览 XXY\|X 确认 '
        Send-Turn "确认 $ticket" '^已修改 XXY\|X$'
        Send-Turn '说话人 小林' '^已切换说话人$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Send-Turn '撤回 #1' '^拒绝登记$'
        Send-Turn '记住 右边最近' '^已登记 依据#5 预览 XXY\|Y 确认 '
    }
    Invoke-Session correction {
        Send-Turn '原文 X|XX' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据#1#2 预览 Y\|XX 确认 '
        Send-Turn '更正 右边最外' '^已登记 依据#8 预览 X\|XY 确认 '
    }
    Invoke-Session replay {
        Send-Turn '原文 X|XX' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据#8 预览 X\|XY 确认 '
        Send-Turn '约定版本 2' '^已切换版本$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Send-Turn '说话人 小林' '^已切换说话人$'
        Send-Turn '约定版本 1' '^已切换版本$'
        Send-Turn '把青羽 X 改为 Y' '^依据#5 预览 X\|YX 确认 '
    }
    Invoke-Session volatile {
        Send-Turn '原文 X|XX' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Send-Turn '记住 右边最近' '^已登记 依据#1 预览 X\|YX 确认 '
    } $ready 'turn.exe'
    $log.committed=Read-Profile $ready
    Confirm-Condition ($log.committed.Count -eq 7) 'one file per original operation'
    foreach($id in 'gap','invalid','truncated','badroot','impossible','unknown'){
        $slots=if($id -eq 'gap'){@(0,2)}elseif($id -eq 'unknown'){@(1)}else{0..1}
        $path=New-Case $id $slots
        $file="$path\p\001"
        if($id -in 'invalid','truncated','impossible'){$raw=[IO.File]::ReadAllBytes($file)}
        if($id -eq 'invalid'){$raw[26]=$raw[26] -bxor 1}
        if($id -eq 'badroot'){[IO.File]::WriteAllText("$path\p\000","CCL2`n")}
        if($id -eq 'truncated'){$raw=[byte[]]$raw[0..178]}
        if($id -eq 'impossible'){
            foreach($pair in @(@(39,4),@(40,2),@(41,1),@(42,0),@(43,0))){
                [BitConverter]::GetBytes([uint32]$pair[1]).CopyTo($raw,4*$pair[0])
            }
            [long]$sum=0
            foreach($i in 0..44){$sum=(257*$sum+2+[BitConverter]::ToUInt32($raw,4*$i))%1000000007}
            [BitConverter]::GetBytes([uint32]$sum).CopyTo($raw,180)
        }
        if($id -in 'invalid','truncated','impossible'){[IO.File]::WriteAllBytes($file,$raw)}
        $before=Read-Profile $path
        $attempt=Invoke-Native "$ready\keep.exe" $path $id ($utf8.GetBytes("查看`n")) text @(2,9)
        $log[$id]=$before
        Confirm-Condition (!$attempt.Length -and (($before|ConvertTo-Json) -ceq ((Read-Profile $path)|ConvertTo-Json))) $id
    }
    $short=New-Case prefix (0..2)
    Invoke-Session blind {
        Send-Turn '原文 X|XX' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据#1#2 预览 Y\|XX 确认 '
    } $short
    $race=New-Case competing @(0)
    Invoke-Session stale {
        Send-Turn '原文 XX|X' '^已载入$'
        Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
        Invoke-Session winner {
            Send-Turn '原文 XX|X' '^已载入$'
            Send-Turn '把青羽 X 改为 Y' '^依据无 仍有歧义$'
            Send-Turn '记住 左边最近' '^已登记 依据#1 预览 XY\|X 确认 '
        } $race
        Send-Turn '记住 右边最外' $null
    } $race 'keep.exe' 2
    $log.race=Read-Profile $race
    Confirm-Condition ($log.race.Count -eq 2) 'competing writer'
    $log.final=Get-Inventory $ready
    foreach($f in $log.initial.Keys){Confirm-Condition ($log.initial[$f] -eq $log.final[$f]) "modified $f"}
    Confirm-Condition ($log.final.Count -eq $log.initial.Count+6) 'unexpected writes'
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
