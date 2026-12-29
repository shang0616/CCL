param([Parameter(Mandatory)][string]$Run,[string]$Cases='target/root/v01')
. "$PSScriptRoot\..\suite\support.ps1"
Confirm-Condition ($Run -cmatch '^v[0-9]{2}$') 'name'
$out="$homeDir\target\witness\$Run"
$ev="$homeDir\docs\evidence\witness\$Run"
Confirm-Condition (!(Test-Path -LiteralPath $out) -and !(Test-Path -LiteralPath $ev)) 'use fresh directory'
$used=$spent=$builds=$space=0
foreach($file in Get-ChildItem docs/evidence/witness/*/result.json -ErrorAction SilentlyContinue){
    $s=Get-Content $file.FullName -Raw|ConvertFrom-Json -AsHashtable
    $used+=$s.calls.Count
    $spent+=$s.wall_ms
    $space+=$s.scratch_bytes
}
Confirm-Condition ($used+33 -le 64 -and $spent -lt 120000 -and $space+33000000 -le 48MB) 'budget'
$casesRoot=(Resolve-Path -LiteralPath $Cases).Path
$programs='base,mirror,lift,start,build,view,observe,forge,relay,desk,inspect,join,turn,keep,compile'.Split(',')
$lab=Get-Content docs/evidence/root/v01/result.json -Raw|ConvertFrom-Json -AsHashtable
$ledger=(Get-Content docs/evidence/suite/v02/result.json -Raw|ConvertFrom-Json -AsHashtable).committed
$log=[ordered]@{run=$Run;os=[Environment]::OSVersion.VersionString;path='';calls=[ordered]@{};cases=[ordered]@{};ok=$false}
New-Folder $out;New-Folder $ev
foreach($f in Get-ChildItem experiments/witness/*,witness/* -File){Copy-Input $f.DirectoryName "$ev/source" $f.Name}
function New-Reader($dir,$key){
    Copy-Input $kit $dir 'base.exe'
    foreach($path in 'forge/compiler','native/port','native/make','root/base','root/emit','suite/target'){
        Copy-Input $homeDir $dir "$path.cclng"
    }
    Copy-Input $homeDir $dir 'witness/emit.cclng' 'root/lift.cclng'
    Copy-Input $homeDir $dir 'witness/使用说明.txt' '先读.txt'
    if($key -eq 'negative'){
        [IO.File]::WriteAllText("$dir\suite\build.cclng","fn main():`n    var x = 0..1`n    print(slotio(1,1,mut x,1))`n",$utf8)
    }else{Copy-Input $homeDir $dir 'witness/main.cclng' 'suite/build.cclng'}
    $inputs=Get-Inventory $dir
    if($key -eq 'reader'){
        $log.inputs=$inputs
        $zip="$ev\CCL-Witness-1.zip"
        [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
        $log.archive=Get-Identity $zip
        [IO.Compression.ZipFile]::ExtractToDirectory($zip,"$out\ready")
        $dir="$out\ready"
    }
    $null=Invoke-Native "$dir\base.exe" $dir "$key-base"
    $null=Invoke-Native "$dir\lift.exe" $dir "$key-lift"
    $log[$key]=Test-Image "$dir\start.exe" $true
    Copy-Input $dir $ev 'start.exe' "$key.bin"
    # The shared harness treats start.exe as a toolchain rebuild. Measure
    # this read-only client alone, with no builder in its executable directory.
    if($key -eq 'reader'){
        Copy-Input $dir "$out\client" start.exe witness.exe
        Confirm-Condition ((Get-Identity "$out\client\witness.exe") -ceq $log.reader.sha) 'reader identity'
    }
}
function Add-Snapshot($to,$from,$n){
    foreach($p in $programs){
        $file="$p.exe"
        if(Test-Path -LiteralPath "$casesRoot\$from\$file"){Copy-Input "$casesRoot\$from" $to $file}
    }
    New-Folder "$to\p"
    for($i=0;$i -le $n;$i++){
        $label='{0:000}' -f $i
        [IO.File]::WriteAllBytes("$to\p\$label",[Convert]::FromBase64String($ledger[$label]))
    }
}
function Read-Trial($key,$ref,$new,$m,$n,$expected,$mutate=''){
    $dir="$out\$key"
    Add-Snapshot "$dir\r" $ref $m
    Add-Snapshot "$dir\t" $new $n
    if($mutate){
        $path="$dir\t\$mutate"
        $b=[IO.File]::ReadAllBytes($path)
        $b[-1]=$b[-1] -bxor 1
        [IO.File]::WriteAllBytes($path,$b)
    }
    if($key -eq 'gap'){Copy-Input "$dir\r" "$dir\t" 'p\006'}
    if($key -eq 'size'){[IO.File]::WriteAllBytes("$dir\t\p\003",([byte[]]::new(183)))}
    $obj=[ordered]@{before=Get-Inventory $dir}
    $log.cases[$key]=$obj
    Confirm-Condition ($spent+$timer.ElapsedMilliseconds -lt 134000 -and $used -lt 64) 'budget'
    $null=Invoke-Native "$out\client\witness.exe" $dir $key
    $obj.after=Get-Inventory $dir
    Confirm-Condition (($obj.before|ConvertTo-Json -Compress) -ceq ($obj.after|ConvertTo-Json -Compress)) "side effect $key"
    Confirm-Condition ($log.calls[$key].stdout -ceq ($expected.Replace(' ',"`n")+"`n")) "$key outcome"
}
try{
    $kit="$casesRoot\ready"
    Confirm-Condition ((Get-Identity "$kit\base.exe") -ceq $lab.initial['base.exe']) 'base identity'
    New-Reader "$out\source" reader
    New-Reader "$out\deny" negative
    New-Folder "$out\deny\r\p"
    $before=Get-Inventory "$out\deny"
    $null=Invoke-Native "$out\deny\start.exe" "$out\deny" write @() text @(9)
    $log.untouched=(($before|ConvertTo-Json -Compress) -ceq ((Get-Inventory "$out\deny")|ConvertTo-Json -Compress))
    Confirm-Condition ($log.untouched -and !$log.calls.write.stdout) 'forbidden write'
    Read-Trial identical ready ready 6 6 '0 6 6 0'
    Read-Trial copied ready second 0 0 '0 0 0 0'
    Read-Trial changed ready changed 6 6 '5 0 0 4'
    Read-Trial early ready early 0 0 '4 0 0 14'
    Read-Trial late changed late 0 0 '4 0 0 6'
    Read-Trial missing early ready 0 0 '4 0 0 14'
    Read-Trial extra ready second 2 6 '1 2 6 3'
    Read-Trial truncated ready second 6 2 '2 6 2 3'
    Read-Trial bothold ready second 2 2 '0 2 2 0'
    Read-Trial diverged ready second 6 3 '3 6 3 2' 'p\002'
    Read-Trial marker ready second 0 0 '6 0 0 0' 'p\000'
    Read-Trial gap ready second 6 2 '6 5 2 6'
    Read-Trial size ready second 6 2 '6 2 2 3'
    for($i=1;$i -le $programs.Count;$i++){
        Read-Trial "image-$i" ready second 0 0 "5 0 0 $i" "$($programs[$i-1]).exe"
    }
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
