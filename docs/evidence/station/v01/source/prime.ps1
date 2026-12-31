param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Station $Run
try{
    $zip="$homeDir\docs\evidence\bindkit\v05\CCL-Bind-1.zip"
    $log.bind=Get-Identity $zip
    Confirm-Condition ($log.bind -ceq $prev.archive) 'parent'
    $inputs="$out\trusted"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$inputs)
    foreach($name in 'base','lift','start'){Invoke-Probe "bring-$name" "$inputs\$name.exe" $inputs}
    $log.compiler=Get-Identity "$inputs\linked.exe"
    Confirm-Condition ($log.compiler -ceq $prev.tool) 'trusted compiler'
    Copy-Input $inputs $out linked.exe cc.exe
    $work="$out\loader"
    Copy-Input station $work prime.plan plan
    $order=0,0,1,2,3,4,5,5,6
    for($i=0;$i -lt $units.Count;$i++){
        $p=$units[$i]
        $key='src/{0:d3}' -f $i
        if($p.StartsWith('@')){Copy-Input station $work $p.Substring(1) $key}
        else{Copy-Input $inputs $work $p $key}
    }
    for($i=0;$i -lt $order.Count;$i++){Copy-Input $work $work ('src/{0:d3}' -f $order[$i]) ([string][char](97+$i))}
    $log.units=Get-Inventory "$work\src"
    Copy-Input station "$out\pack" unite.plan plan
    Copy-Input $work "$out\pack" src/000 a
    Copy-Input $work "$out\pack" src/006 b
    Copy-Input station "$out\pack" unite.cclng c
    Invoke-Probe packer "$out\cc.exe" "$out\pack"
    Invoke-Probe pack "$out\pack\linked.exe" $work
    Test-Capsule "$work\source" "$work\src"
    Invoke-Probe loader "$out\cc.exe" $work
    Invoke-Probe prime "$work\linked.exe" $work "7`n" 0 "1`n"
    $root="$out\first"
    Copy-Input $work $root source
    Copy-Input $work $root stage station.exe
    New-Folder "$root\bin"
    $log.initial=Get-Inventory $root
    $log.sizes=@((Get-Item "$root\source").Length,(Get-Item "$root\station.exe").Length)
    Invoke-Probe build "$root\station.exe" $root "1`n" 0 $sequence
    $log.products=Get-Products "$root\bin"
    foreach($item in $log.initial.Keys){Confirm-Condition ($log.products[$item] -ceq $log.initial[$item]) "generation $item"}
    Invoke-Probe readback "$root\station.exe" $root "0`n" 0 $sequence
    $log.ok=$true
}catch{Stop-Station $_;throw}finally{Close-Run}
