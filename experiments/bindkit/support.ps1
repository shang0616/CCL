# External observer. No script enters the distributed kit or a child environment.
. "$PSScriptRoot\..\suite\support.ps1"
function Open-Bind($batch){
    Confirm-Condition ($batch -cmatch '^[bv][0-9]{2}$') 'batch id'
    $script:ev="$homeDir\docs\evidence\bindkit\$batch"
    $script:out="$homeDir\target\bindkit\$batch"
    Confirm-Condition (!(Test-Path $ev) -and !(Test-Path $out)) 'choose a fresh directory'
    $script:spent=0;$script:used=0;$script:builds=0
    foreach($old in Get-ChildItem docs/evidence/bindkit/*/result.json -ErrorAction SilentlyContinue){
        $v=Get-Content $old.FullName -Raw|ConvertFrom-Json -AsHashtable
        $script:spent+=$v.wall_ms
        $script:used+=$v.calls.Count
        $script:builds+=@($v.calls.Values|Where-Object {$_.exe -in 'start.exe','build.exe'}).Count
    }
    $script:log=[ordered]@{run=$batch;os=[Environment]::OSVersion.VersionString;path='';calls=[ordered]@{};ok=$false}
    New-Folder $ev;New-Folder $out
    foreach($p in Get-ChildItem bindkit/*,experiments/bindkit/* -File){Copy-Input $p.DirectoryName "$ev/source" $p.Name}
}
function Write-Input($name,$line){[IO.File]::WriteAllBytes($name,$utf8.GetBytes($line))}
function Get-Kit($dir){
    $archive="$homeDir\docs\evidence\root\b01\CCL-Root-1.zip"
    $log.root=Get-Identity $archive
    Confirm-Condition ($log.root -eq '1ae576ed04eadeef7c5d7a09e5e9d6f7094bbdee8836e39da99728c77bb7b1ae') 'root'
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,"$out\input")
    foreach($f in 'base.exe','forge/compiler.cclng','native/port.cclng','native/make.cclng','root/base.cclng','root/emit.cclng'){
        Copy-Input "$out\input" $dir $f
    }
    Copy-Input bindkit $dir kit.cclng suite/target.cclng
    Copy-Input bindkit $dir profiles.cclng suite/build.cclng
    Copy-Input "$out\input" $dir turn/stream.cclng
    Copy-Input bindkit $dir lift.cclng root/lift.cclng
    Write-Input "$dir\plan" "1 0`n"
}
function Get-Reference {
    $ref="$out\input"
    foreach($exe in 'base','lift','start'){$null=Invoke-Native "$ref\$exe.exe" $ref "reference-$exe"}
    $record=Get-Content docs/evidence/root/v01/result.json -Raw|ConvertFrom-Json -AsHashtable
    foreach($name in 'view.exe','observe.exe','keep.exe','compile.exe'){
        Confirm-Condition ((Get-Identity "$ref\$name") -ceq $record.complete[$name]) "reference $name"
    }
    return $ref
}
function New-Compiler($dir){
    $null=Invoke-Native "$dir\base.exe" $dir seed
    $null=Invoke-Native "$dir\lift.exe" $dir lift
    $null=Invoke-Native "$dir\start.exe" $dir first
    $next="$out\next"
    foreach($name in 'forge/compiler.cclng','native/port.cclng','native/make.cclng','suite/target.cclng','suite/build.cclng','turn/stream.cclng','plan'){Copy-Input $dir $next $name}
    Copy-Input $dir $next linked.exe cc.exe
    $log.next=Get-Inventory $next
    $null=Invoke-Native "$next\cc.exe" $next second
    $log.tool=Get-Identity "$dir\start.exe"
    Confirm-Condition ($log.tool -ceq (Get-Identity "$next\cc.exe") -and $log.tool -ceq (Get-Identity "$next\linked.exe")) 'compiler generations'
    $log.imports=@(Read-Imports "$next\linked.exe")
    Confirm-Condition (($log.imports -join ',') -ceq (($apiNames|ForEach-Object{"KERNEL32.dll/$_"}) -join ',')) 'import set'
    $script:cc="$next\linked.exe"
}
function Invoke-Link($tag,$plan,$units,$code=0){
    $dir="$out\$tag"
    New-Folder $dir
    Write-Input "$dir\plan" $plan
    for($i=0;$i -lt $units.Count;$i++){ Write-Input "$dir\$([char](97+$i))" $units[$i] }
    $null=Invoke-Native $cc $dir $tag @() text @($code)
    $log.calls[$tag].plan=$plan
    $log.calls[$tag].inputs=Get-Inventory $dir
    Confirm-Condition ((Test-Path "$dir\linked.exe") -eq ($code -eq 0)) $tag
    return "$dir\linked.exe"
}
