param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\review.ps1"
Open-Station $Run
try{
    $inputs="$out\package"
    foreach($name in $prior.initial.Keys){Copy-Input $known $inputs $name}
    foreach($folder in 'bin','src','try'){New-Folder "$inputs\$folder"}
    foreach($name in 'units.json','使用说明.txt'){Copy-Input station $inputs $name}
    foreach($name in 'note.txt','query.txt'){Copy-Input station "$inputs\demo" $name}
    foreach($name in 'open.ints','late.ints'){Copy-Input "$homeDir\target\station\b03\trusted\demo\forge\demo" "$inputs\demo" $name}
    foreach($name in 'w/000','p/000'){Copy-Input "$homeDir\target\station\b03\trusted\demo" "$inputs\demo" $name}
    Copy-Input station "$inputs\example" report.cclng a
    Copy-Input station "$inputs\example" example.cclng b
    Copy-Input station "$inputs\example" example.plan plan
    $log.initial=Get-Inventory $inputs
    $zip="$ev\CCL-Station-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($inputs,$zip)
    $log.archive=Get-Identity $zip
    $root="$out\clean"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$root)
    Test-Same (Get-Inventory $root) $log.initial 'package'
    foreach($key in $prior.initial.Keys){Confirm-Condition ($log.initial[$key] -ceq $prior.initial[$key]) 'parent pair'}
    $first="$root\bin"
    $second="$first\bin"
    Invoke-Probe build "$root\station.exe" $root "1`n" 0 $sequence
    $log.first=Get-Products $first
    Test-Same $log.first $prior.products 'first'
    Invoke-Probe verify "$root\station.exe" $root "0`n" 0 $sequence
    Test-Same (Get-Inventory $first) $prior.products 'unchanged'
    New-Folder $second
    Invoke-Probe rebuild "$first\station.exe" $first "1`n" 0 $sequence
    $log.second=Get-Products $second
    Test-Same $log.first $log.second 'second'
    Invoke-Probe audit "$first\audit.exe" $first "0`n" 0 $sequence
    Test-Same (Get-Inventory $second) $log.second 'unchanged'
    $d="$root\demo"
    $q=[IO.File]::ReadAllText("$d\open.ints")
    Invoke-Probe open "$first\view.exe" $d $q 0 $direct.calls.open.stdout
    $next=$log.calls.open.output+[IO.File]::ReadAllText("$d\late.ints")
    Invoke-Probe observe "$first\observe.exe" $d $next 0 $direct.calls.first.stdout
    Invoke-Probe note "$first\keep.exe" $d ([IO.File]::ReadAllText("$d\note.txt"))
    Confirm-Condition ($log.calls.note.output -cmatch '已登记 依据#1 预览 Y\|X 确认 [0-9a-f]{16}\n依据#1\n$') 'note'
    Invoke-Probe save "$first\save.exe" $d '' 0 "2`n1`n"
    $log.anchor=[Convert]::ToBase64String([IO.File]::ReadAllBytes("$d\anchor"))
    Confirm-Condition ($log.anchor -ceq $prev.anchors.original) 'reference bytes'
    $dest="$root\recovered"
    Copy-Input $d $dest anchor
    New-Folder "$dest\w";New-Folder "$dest\p"
    Invoke-Probe recover "$second\restore.exe" $dest '' 0 "2`n1`n"
    Invoke-Probe check "$second\check.exe" $dest '' 0 "1`n2`n2`n2`n1`n1`n1`n1`n"
    Invoke-Probe replay "$second\view.exe" $dest "-1`n" 0 $prev.calls.oldRead.reply
    Invoke-Probe recall "$second\keep.exe" $dest ([IO.File]::ReadAllText("$d\query.txt"))
    Confirm-Condition ($log.calls.recall.output -cmatch '^就绪\n已载入\n依据#1 预览 Y\|X 确认 [0-9a-f]{16}\n依据#1\n$') 'recall'
    $log.recovered=Get-Inventory $dest
    Test-Same $log.recovered $prev.cases.restored.before 'recovered state'
    $ex="$root\example"
    Invoke-Probe compile "$second\ccl.exe" $ex
    $log.example=Get-Identity "$ex\linked.exe"
    Invoke-Probe result "$ex\linked.exe" $ex $log.calls.check.output 0 "3`n"
    Invoke-Probe noEvidence "$ex\linked.exe" $ex "0`n" 0 "-1`n"
    Test-Same (Get-Inventory $second) $log.first 'tools'
    $log.ok=$true
}catch{Stop-Station $_;throw}finally{Close-Run}
