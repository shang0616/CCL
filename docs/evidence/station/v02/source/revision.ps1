param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\review.ps1"
Open-Station $Run
try{
    Test-Authority
    $same=New-Parent 'same'
    Test-Export $same unpack
    Test-Closed refusePack $same 3 9
    Invoke-Probe repack "$same\station.exe" $same "3`n" 0 "41`n42`n"
    $log.roundtrip=Get-Inventory "$same\try"
    Test-Same $log.roundtrip $prior.initial 'roundtrip'
    Test-Closed compareSame $same 4 0 "41`n42`n"
    $dir=New-Parent 'revision'
    Test-Export $dir extract
    # Controlled source edits in the private copy only. No grant change.
    $m=[IO.File]::ReadAllText("$dir\src\006")
    $n=$m.Replace('ensure(size>=88','ensure(len(offs)==29 and size>=88')
    Confirm-Condition ($n -cne $m) 'generator edit'
    [IO.File]::WriteAllText("$dir\src\006",$n)
    $before=[IO.File]::ReadAllText("$dir\src\009")
    Confirm-Condition ($before.Trim() -ceq "fn grant() -> I64:`n    return 0") 'view source'
    [IO.File]::WriteAllText("$dir\src\009",$before.Replace('return 0','return 0+0'))
    $log.revised=Get-Inventory "$dir\src"
    $response="106`n109`n41`n42`n"
    Invoke-Probe revise "$dir\station.exe" $dir "3`n" 0 $response
    Test-Capsule "$dir\try\source" "$dir\src"
    Test-Closed compareDraft $dir 4 0 $response
    $log.draft=Get-Inventory "$dir\try"
    # Cross-build the new seed using the previous Bind file compiler and
    # independent raw units. No use of the new image up to this point.
    $other="$out\cross"
    Copy-Input station $other prime.plan plan
    $order=0,0,1,2,3,4,5,5,6
    for($i=0;$i -lt 9;$i++){Copy-Input "$dir\src" $other ('{0:d3}' -f $order[$i]) ([string][char](97+$i))}
    Copy-Input "$dir\try" $other source
    $cc="$known\bin\ccl.exe"
    Invoke-Probe priorCompiler $cc $other
    Invoke-Probe otherSeed "$other\linked.exe" $other "7`n" 0 "1`n"
    $log.cross=Get-Identity "$other\stage"
    Confirm-Condition ($log.cross -ceq $log.draft['station.exe'] -and $log.cross -cne $prior.initial['station.exe']) 'candidate identity'
    $view="$out\view"
    Copy-Input "$dir\src" $view 023 plan
    $ids=7,8,9,11,12,13,14
    for($i=0;$i -lt 7;$i++){Copy-Input "$dir\src" $view ('{0:d3}' -f $ids[$i]) ([string][char](97+$i))}
    Invoke-Probe otherView $cc $view
    $log.variant=Get-Identity "$view\linked.exe"
    Confirm-Condition ($log.variant -cne $prior.products['view.exe']) 'view edit'
    # Only this independently reconstructed, reviewed pair may run.
    $candidate="$dir\try"
    New-Folder "$candidate\bin"
    Invoke-Probe newBuild "$candidate\station.exe" $candidate "1`n" 0 $sequence
    $log.new=Get-Inventory "$candidate\bin"
    $diff=@($prior.products.Keys|Where-Object {$prior.products[$_] -cne $log.new[$_]})
    Confirm-Condition (($diff -join ',') -ceq 'audit.exe,source,station.exe,view.exe' -and $log.new['view.exe'] -ceq $log.variant) 'impact set'
    Test-Closed localPass $candidate 0 0 $sequence
    foreach($p in $log.new.Keys){Copy-Input "$candidate\bin" "$dir\bin" $p}
    # No slot is reported before its bytes match, including the first image.
    Test-Closed foreign $dir 0 2 ''
    foreach($swap in 'view.exe','source'){
        $mixed=New-Parent ("mixed-"+$swap)
        foreach($p in $log.new.Keys){
            if($p -eq $swap){Copy-Input "$candidate\bin" "$mixed\bin" $p}
            else{Copy-Input "$known\bin" "$mixed\bin" $p}
        }
        $prefix=if($swap -eq 'view.exe'){"3`n2`n4`n5`n"}else{"3`n"}
        Test-Closed ("swap-"+$swap) $mixed 0 2 $prefix
    }
    $demo="$out\demo"
    Copy-Input "$homeDir\target\station\b03\trusted\demo" $demo w/000
    Invoke-Probe behavior "$candidate\bin\view.exe" $demo $direct.calls.open.stdin 0 $direct.calls.open.stdout
    $log.ok=$true
}catch{Stop-Station $_;throw}finally{Close-Run}
