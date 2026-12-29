# External PowerShell 7 measurement and packaging, excluded from the runtime.
$ErrorActionPreference='Stop'
$homeDir=(Get-Location).Path
$manifest=@('forge\compiler.cclng','native\port.cclng','native\make.cclng','examples\relay\main.cclng','examples\chuzhi\live.cclng','forge\view.cclng','forge\observe.cclng','forge\batch.cclng','forge\handoff.cclng','native\session.cclng','cell\gate.cclng','examples\sensebook\main.cclng','examples\chuzhi\desk.cclng','forge\inspect.cclng','forge\join.cclng','start.exe','build.exe','view.exe','observe.exe','forge.exe','relay.exe','desk.exe','inspect.exe','join.exe')
$apiNames='GetStdHandle,ReadFile,WriteFile,ExitProcess,GetLastError,CreateFileA,GetFileSizeEx,CloseHandle,FlushFileBuffers,MoveFileExA,GetCurrentProcessId,GetFileAttributesA'.Split(',')
$timer=[Diagnostics.Stopwatch]::StartNew()
function Confirm-Condition($ok,$message){ if(!$ok){ throw $message } }
function Get-Identity([string]$path){ (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash }
function Get-Digest([byte[]]$bytes){ [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)) }
function Save-Data($path,$obj){ [IO.File]::WriteAllText($path,($obj|ConvertTo-Json -Depth 16)+"`n") }
function New-Folder($path){ [void][IO.Directory]::CreateDirectory($path) }
function Copy-Input($base,$to,$name,$target=$name){
    $dest=Join-Path $to $target
    New-Folder (Split-Path $dest)
    [IO.File]::Copy((Join-Path $base $name),$dest)
}
function Open-Run($run){
    Confirm-Condition ($run -cmatch '^[bv][0-9]{2}$') 'run name'
    $script:out="$homeDir\target\direct\$run"
    $script:ev="$homeDir\docs\evidence\direct\$run"
    Confirm-Condition (!(Test-Path -LiteralPath $out) -and !(Test-Path -LiteralPath $ev)) 'use fresh run'
    $script:used=0; $script:spent=0; $script:builds=0
    foreach($old in Get-ChildItem docs/evidence/direct/*/result.json -ErrorAction SilentlyContinue){
        $item=Get-Content -LiteralPath $old.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:used+=$item.calls.Count; $script:spent+=$item.wall_ms
        $script:used+=$item.external.Count
        $script:builds+=@($item.calls.Values|Where-Object {$_.exe -in 'start.exe','build.exe'}).Count
    }
    $script:log=[ordered]@{run=$run;os=[Environment]::OSVersion.VersionString;arch=$env:PROCESSOR_ARCHITECTURE;path='';calls=[ordered]@{};ok=$false}
    New-Folder $out; New-Folder $ev
    foreach($p in Get-ChildItem experiments/direct/*,native/* -File){Copy-Input $p.DirectoryName "$ev/source" $p.Name}
}
function Close-Run{
    $log.wall_ms=$timer.ElapsedMilliseconds
    $log.scratch_bytes=(Get-ChildItem $out -Recurse -File|Measure-Object Length -Sum).Sum
    Save-Data "$ev/result.json" $log
    Write-Host "$($log.run) $($log.ok) $($timer.ElapsedMilliseconds)ms $($log.calls.Count) processes"
}
function New-Native($exe,$cwd,[switch]$DropOutput){
    if((Split-Path $exe -Leaf) -in 'start.exe','build.exe'){$script:builds++}
    $script:used++
    Confirm-Condition ($used -le 200 -and $builds -le 12 -and $spent+$timer.ElapsedMilliseconds -lt 395000) 'budget'
    $psi=[Diagnostics.ProcessStartInfo]::new($exe)
    $psi.WorkingDirectory=$cwd
    $psi.Environment.Clear()
    $psi.Environment['SystemRoot']=$env:SystemRoot
    $psi.Environment['PATH']=''
    $psi.UseShellExecute=$false
    $psi.CreateNoWindow=$true
    $psi.RedirectStandardInput=$psi.RedirectStandardOutput=$psi.RedirectStandardError=$true
    $watch=[Diagnostics.Stopwatch]::StartNew()
    $proc=[Diagnostics.Process]::Start($psi)
    $mem=[IO.MemoryStream]::new()
    $pipe=$proc.StandardOutput.BaseStream
    if($DropOutput){$pipe.Close();$task=[Threading.Tasks.Task]::CompletedTask}
    else{$task=$pipe.CopyToAsync($mem)}
    return @{p=$proc;timer=$watch;data=$mem;copy=$task;errors=$proc.StandardError.ReadToEndAsync()}
}
function Send-Bytes($job,[byte[]]$data){
    try{$job.p.StandardInput.BaseStream.Write($data)}finally{$job.p.StandardInput.Close()}
}
function Complete-Call($job,$tag,[byte[]]$data,$mode='text'){
    $p=$job.p
    $timed=!$p.WaitForExit(15000)
    if($timed){$p.Kill();$p.WaitForExit()}
    $job.copy.GetAwaiter().GetResult()|Out-Null
    $bytes=$job.data.ToArray()
    $entry=[ordered]@{exe=(Split-Path $p.StartInfo.FileName -Leaf);image=Get-Identity $p.StartInfo.FileName;exit=$p.ExitCode;timeout=$timed;wall_ms=$job.timer.ElapsedMilliseconds;cpu_ms=$p.TotalProcessorTime.TotalMilliseconds;stdin_sha=Get-Digest $data;stdout_sha=Get-Digest $bytes;size=$bytes.Length;stderr=$job.errors.Result}
    if($mode -eq 'text'){
        $entry.stdin=[Text.Encoding]::ASCII.GetString($data)
        $entry.stdout=[Text.Encoding]::ASCII.GetString($bytes)
    }
    $log.calls[$tag]=$entry
    $p.Dispose()
    Confirm-Condition (!$timed -and !$entry.stderr) $tag
    return ,$bytes
}
function Invoke-Native($exe,$cwd,$tag,[byte[]]$data=@(),$mode='text',$allowed=@(0)){
    $job=New-Native $exe $cwd
    Send-Bytes $job $data
    $bytes=Complete-Call $job $tag $data $mode
    Confirm-Condition ($log.calls[$tag].exit -in $allowed) "$tag exit $($log.calls[$tag].exit)"
    return ,$bytes
}
# Walk the actual PE sections, import descriptors and terminators.
function Test-Image($path,$fileRole){
    $b=[IO.File]::ReadAllBytes($path)
    function Read-U32($n){[BitConverter]::ToUInt32($b,$n)}
    function Read-Name($n){[Text.Encoding]::ASCII.GetString($b,$n,[Array]::IndexOf($b,[byte]0,$n)-$n)}
    $pe=Read-U32 60
    $opt=$pe+24
    $sec=$opt+[BitConverter]::ToUInt16($b,($pe+20))
    $delta=(Read-U32 ($sec+52))-(Read-U32 ($sec+60))
    $desc=(Read-U32 ($opt+120))-$delta
    Confirm-Condition ((Read-U32 $pe) -eq 17744 -and (Read-U32 ($pe+4)) -eq 0x28664 -and (Read-Name ((Read-U32 ($desc+12))-$delta)) -eq 'kernel32.dll') $path
    for($k=0;$k -lt 5;$k++){Confirm-Condition ((Read-U32 ($desc+20+4*$k)) -eq 0) 'second DLL'}
    $list=(Read-U32 $desc)-$delta
    $names=@()
    for($k=0;$k -lt 32;$k++){
        $rva=[BitConverter]::ToInt64($b,($list+8*$k))
        if(!$rva){break}
        $names+=Read-Name ($rva-$delta+2)
    }
    $count=if($fileRole){12}else{5}
    Confirm-Condition (($names -join ',') -ceq ($apiNames[0..($count-1)] -join ',')) "imports $names"
    return @{sha=Get-Digest $b;size=$b.Length;dll='KERNEL32.dll';imports=$names}
}
function Get-Products($dir){
    $table=[ordered]@{}
    foreach($i in 16..23){
        $name=$manifest[$i]
        $table[$name]=Test-Image "$dir\$name" ($i -le 18)
        if($i -ge 19){Confirm-Condition ($table[$name].sha -eq $oldForge.images[$name].sha256) $name}
    }
    Confirm-Condition ($table['build.exe'].sha -eq (Get-Identity "$dir\start.exe")) 'self'
    return $table
}
$oldForge=Get-Content docs/evidence/forge/a02/result.json -Raw|ConvertFrom-Json -AsHashtable
