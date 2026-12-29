param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Suite $Run 46 2
function Read-OnlyCall($label,$dir,$body,$exit=0){
    $b=$utf8.GetBytes($body)
    $output=Invoke-Native "$ready\keep.exe" $dir $label $b binary @($exit)
    $log.calls[$label].request=$body
    $log.calls[$label].reply=$utf8.GetString($output)
    return $log.calls[$label].reply
}
try{
    $zip="$homeDir\docs\evidence\suite\b02\CCL-Suite-1.zip"
    $ready="$out\ready"
    $log.archive=Get-Identity $zip
    Confirm-Condition ($log.archive -eq 'F94993589019A2F4D4D1D2DFBBD549328FD38891C14F17225DAE5963D5D5CB9F') 'archive'
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$ready)
    $log.initial=Get-Inventory $ready
    $null=Invoke-Native "$ready\start.exe" $ready build
    $log.products=Test-Tools $ready
    $log.fresh=Get-Inventory $ready
    $null=Invoke-Native "$ready\build.exe" $ready verify
    Confirm-Condition (($log.fresh|ConvertTo-Json) -ceq ((Get-Inventory $ready)|ConvertTo-Json)) 'rebuild changed a file'
    # Start with just the separate local file compiler and a pure source program.
    $dir="$out\bootstrap"
    Copy-Input $ready $dir 'compile.exe'
    Copy-Input $ready $dir 'forge\compiler.cclng' 'program.cclng'
    $log.only=Get-Inventory $dir
    $null=Invoke-Native "$dir\compile.exe" $dir file-bootstrap
    $log.new_compiler=Test-Image "$dir\program.exe" $false
    Confirm-Condition ($log.new_compiler.sha -eq $log.products['forge.exe'].sha) 'file to native compiler'
    $bytes=Invoke-Native "$dir\program.exe" $dir next ([IO.File]::ReadAllBytes("$dir\program.cclng")) binary
    Confirm-Condition ((Get-Digest $bytes) -eq $log.new_compiler.sha) 'stream from file compiler'
    foreach($name in 'forge\compiler.cclng','examples\relay\main.cclng','forge\inspect.cclng','forge\join.cclng'){
        $exe=@{'forge\compiler.cclng'='forge';'examples\relay\main.cclng'='relay';'forge\inspect.cclng'='inspect';'forge\join.cclng'='join'}[$name]
        $image=Invoke-Native "$dir\program.exe" $dir "emit-$exe" ([IO.File]::ReadAllBytes("$ready\$name")) binary
        Confirm-Condition ((Get-Digest $image) -eq $log.products["$exe.exe"].sha) $name
    }
    $case="$out\permitted"
    Copy-Input $ready $case 'p\000'
    $lead="原文 X|X`n把青羽 X 改为 Y`n"
    $r=Read-OnlyCall max $case ($lead+("记住 左边最近`n"*64)+"更正 右边最近`n历史`n")
    Confirm-Condition ($r -match '拒绝登记\n依据#1#2.*#63#64\n$') 'over limit'
    $r=Read-OnlyCall restart $case ($lead+"撤回 #1`n历史`n")
    Confirm-Condition ($r -match '#64 预览 Y\|X 确认 [0-9a-f]{16}\n拒绝登记\n依据#1#2.*#63#64\n$') 'full history'
    $log.max=Get-Inventory $case
    Confirm-Condition ($log.max.Count -eq 65) 'wrong ledger size'
    $case="$out\chain"
    Copy-Input $ready $case 'p\000'
    $null=Read-OnlyCall roots $case ($lead+"记住 左边最近`n记住 右边最近`n更正 左边最近`n")
    # Recompute the fold after assigning a fake post-correction length.
    $path="$case\p\003"
    $bytes=[IO.File]::ReadAllBytes($path)
    $log.original=[Convert]::ToBase64String($bytes)
    $bytes[12]=3
    [long]$sum=0
    foreach($i in 0..44){$sum=(257*$sum+2+[BitConverter]::ToUInt32($bytes,4*$i))%1000000007}
    [BitConverter]::GetBytes([uint32]$sum).CopyTo($bytes,180)
    [IO.File]::WriteAllBytes($path,$bytes)
    $log.altered=[Convert]::ToBase64String($bytes)
    $outcome=Read-OnlyCall illegal $case $lead 2
    Confirm-Condition (!$outcome -and !(Test-Path "$case\p\004")) 'invalid replay'
    # A nonempty source cannot silently benefit from a pre-existing output.
    $case="$out\bad"
    Copy-Input $ready $case 'compile.exe'
    [IO.File]::WriteAllText("$case\program.cclng","fn main():`n    print(x)`n")
    $null=Invoke-Native "$case\compile.exe" $case invalid-source @() text @(2)
    Confirm-Condition (!(Test-Path "$case\program.exe")) 'rejected source'
    # Direct evidence application, separate from the scoped memory application.
    $case="$out\events"
    Copy-Input $ready $case 'w\000'
    $a=Invoke-Native "$ready\view.exe" $case open ([IO.File]::ReadAllBytes("$ready\forge\demo\open.ints"))
    $frame=[byte[]]($a+[IO.File]::ReadAllBytes("$ready\forge\demo\late.ints"))
    $null=Invoke-Native "$ready\view.exe" $case denied $frame
    $null=Invoke-Native "$ready\observe.exe" $case first $frame
    foreach($key in 'open','denied','first'){
        Confirm-Condition ($log.calls[$key].stdout -ceq $direct.calls[$key].stdout) $key
    }
    Confirm-Condition (($log.fresh|ConvertTo-Json) -ceq ((Get-Inventory $ready)|ConvertTo-Json)) 'dirty kit'
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
