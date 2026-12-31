# Cold path from only the entries of the final archive.
function Test-Ship{
    $bridge=Get-Content docs/evidence/pulse/v03/result.json -Raw|ConvertFrom-Json -AsHashtable
    $dialog=Get-Content docs/evidence/pulse/v05/result.json -Raw|ConvertFrom-Json -AsHashtable
    $seed="$out\base";$kit="$out\package"
    [IO.Compression.ZipFile]::ExtractToDirectory($parent,$seed)
    foreach($file in 'station.exe','source'){Copy-Input $seed $kit $file}
    foreach($folder in 'work','fresh'){
        foreach($file in 'w/000','p/000'){Copy-Input "$seed\demo" "$kit\$folder" $file}
    }
    New-Folder "$kit\bin"
    Copy-Input pulse $kit 使用说明.txt
    Copy-Input pulse $kit prep.plan prep/plan
    Copy-Input pulse $kit prep.cclng prep/a
    Copy-Input pulse $kit dialog.plan recipe
    Copy-Input pulse $kit events.cclng add/000
    Copy-Input pulse $kit loop.cclng add/001
    Copy-Input pulse $kit dialog.cclng add/002
    [IO.File]::WriteAllText("$kit\make.ints","1`n"+$selection+"30`n")
    [IO.File]::WriteAllText("$kit\check.ints","0`n"+$selection+"30`n")
    [IO.File]::WriteAllText("$kit\demo.txt",$flow+$repair)
    [IO.File]::WriteAllText("$kit\query.txt","0 9 1`n0 21 2`n")
    $zip="$ev\CCL-Pulse-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($kit,$zip)
    $log.zip=Get-Identity $zip
    $r="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$r)
    $log.contents=Get-Inventory $r
    Check-Set $log.contents (Get-Inventory $kit) 'extraction'
    Build-Extension $r
    Confirm-Condition ($log.loader -ceq $bridge.loader) 'loader'
    $sizes="5067`n5408`n32`n2973`n3222`n3796`n3701`n4245`n2794`n95`n"
    foreach($mode in 'make','check'){
        Run-Image $mode $loader $r ([IO.File]::ReadAllText("$r\$mode.ints")) 0 $sizes
    }
    $log.units=[ordered]@{}
    foreach($k in 'a','b','c','d','e','f','g','h','i','plan'){$log.units[$k]=Get-Identity "$r\$k"}
    Run-Image app $cc $r
    $app="$r\linked.exe"
    $log.dialog=Get-Identity $app
    $manual=[IO.File]::ReadAllText("$r\使用说明.txt")
    Confirm-Condition ($log.dialog -ceq $dialog.liveDialog -and $manual.Contains($log.dialog.ToLowerInvariant()) -and $manual.Contains($log.loader.ToLowerInvariant())) 'application identity'
    Run-Image demo $app "$r\work" ([IO.File]::ReadAllText("$r\demo.txt")) 0 $baseline.calls.flow.stdout
    Run-Image query $app "$r\work" ([IO.File]::ReadAllText("$r\query.txt")) 0 "7 0 9 1 0 0 7 1 7 3 -1 3`n7 0 21 2 0 0 1 1 1 1 1 1`n"
    $log.slots=Get-Inventory "$r\work\w"
    Check-Set $log.slots $baseline.slots 'final state'
    Run-Image wait $app "$r\fresh" "1 $one`n6 2`n-1`n0 9 1`n"
    Confirm-Condition ($log.calls.wait.stdout.EndsWith("1 11 9 1 1`n1 0 9 1 0 0 7 1 7 0 -1 0`n")) 'no feedback'
    Run-Image save "$r\bin\save.exe" "$r\work" '' 0 "7`n0`n"
    $dest="$out\new";New-Folder "$dest\w";New-Folder "$dest\p"
    Copy-Input "$r\work" $dest anchor
    Run-Image restore "$r\bin\restore.exe" $dest '' 0 "7`n0`n"
    Run-Image compare "$r\bin\check.exe" $dest '' 0 "1`n7`n7`n7`n1`n0`n0`n0`n"
    Run-Image restored $app $dest ([IO.File]::ReadAllText("$r\query.txt")) 0 $log.calls.query.stdout
    Check-Set (Get-Inventory "$dest\w") $baseline.slots 'cold recovery'
    $log.recovered=Get-Inventory $dest
    $log.raw=[ordered]@{}
    foreach($f in Get-ChildItem "$dest\w" -File){$log.raw[$f.Name]=[Convert]::ToHexString([IO.File]::ReadAllBytes($f.FullName))}
}
