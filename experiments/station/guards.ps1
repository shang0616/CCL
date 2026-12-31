param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\review.ps1"
Open-Station $Run
try{
    Test-Authority
    $blocked=New-Parent blocked
    Test-Closed noBuild $blocked 1 9 ''
    Test-Closed noExport $blocked 2 9 ''
    Copy-Input "$known\bin" "$blocked\bin" ready
    Test-Closed occupied $blocked 1 2 '' "$blocked\station.exe"
    $cut=New-Parent interrupted
    foreach($p in 'station.exe','source','audit.exe','ccl.exe'){Copy-Input "$known\bin" "$cut\bin" $p}
    Test-Closed interrupted $cut 0 2 ''
    $bad=New-Parent header
    $data=[IO.File]::ReadAllBytes("$bad\source")
    $data[6]=255
    [IO.File]::WriteAllBytes("$bad\source",$data)
    Test-Closed header $bad 1 2 '' "$bad\station.exe"
    # Valid but wrong source and view were tested as mixed builds.
    foreach($file in $prior.products.Keys){
        if($file -in 'view.exe','source'){continue}
        $d=New-Parent "change-$file"
        foreach($item in $prior.products.Keys){Copy-Input "$known\bin" "$d\bin" $item}
        $path="$d\bin\$file"
        $data=[IO.File]::ReadAllBytes($path)
        $data[-1]=$data[-1] -bxor 1
        [IO.File]::WriteAllBytes($path,$data)
        Test-Closed $file $d 0 2 ''
    }
    # Negative control for exaggerated "whole directory" claims. The
    # verifier can only attest listed paths, never directory membership.
    $extra=New-Parent extra
    foreach($item in $prior.products.Keys){Copy-Input "$known\bin" "$extra\bin" $item}
    [IO.File]::WriteAllText("$extra\bin\unlisted","not in the grant table")
    Test-Closed extra $extra 0 0 $sequence
    $log.ok=$true
}catch{Stop-Station $_;throw}finally{Close-Run}
