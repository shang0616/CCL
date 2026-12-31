param([Parameter(Mandatory)][string]$Run,[switch]$Ship)
. "$PSScriptRoot\support.ps1"
if($Ship){. "$PSScriptRoot\ship.ps1"}
$baseline=Get-Content docs/evidence/pulse/v02/result.json -Raw|ConvertFrom-Json -AsHashtable
function New-Extras($dir,$mode='live'){
    Copy-Input pulse $dir events.cclng add/000
    Copy-Input pulse $dir loop.cclng add/001
    $plan=[IO.File]::ReadAllText("$homeDir\pulse\live.plan")
    if($mode -eq 'watch'){$plan=$plan.Replace('m w','r w')}
    [IO.File]::WriteAllText("$dir\recipe",$plan)
}
function Build-Extension($r){
    Run-Image build "$r\station.exe" $r "1`n" 0 $sequence
    Run-Image verify "$r\station.exe" $r "0`n" 0 $sequence
    $log.station=Get-Products "$r\bin"
    Check-Set $log.station $prior.first 'parent'
    $script:cc="$r\bin\ccl.exe"
    Run-Image prep $cc "$r\prep"
    $script:loader="$r\prep\linked.exe"
    $log.loader=Get-Identity $loader
    $log.imports=@(Read-Imports $loader)
    Confirm-Condition (($log.imports -join ',') -ceq (($apiNames|ForEach-Object{"KERNEL32.dll/$_"}) -join ',')) 'prep imports'
}
function Select-Project($dir,$role,$selection){
    Run-Image "$role-create" $loader $dir ("1`n"+$selection)
    Run-Image "$role-check" $loader $dir ("0`n"+$selection) 0 $log.calls["$role-create"].stdout
    $log[$role+'Project']=[ordered]@{}
    foreach($k in 'a','b','c','d','e','f','g','h','plan'){$log[$role+'Project'][$k]=Get-Identity "$dir\$k"}
    Run-Image $role $cc $dir
    $log[$role]=Get-Identity "$dir\linked.exe"
    Confirm-Condition ($log[$role] -ceq $baseline[$role]) "alternate build $role"
}
function Test-Bridge{
    $r="$out\base"
    [IO.Compression.ZipFile]::ExtractToDirectory($parent,$r)
    Copy-Input pulse $r prep.plan prep/plan
    Copy-Input pulse $r prep.cclng prep/a
    New-Extras $r
    Build-Extension $r
    Run-Image missing $loader $r ("1`n"+$selection.Replace("29`n","30`n")) 2 ''
    Run-Image badIndex $loader $r ("1`n"+$selection.Replace("29`n","37`n")) 2 ''
    Confirm-Condition (!(Test-Path "$r\a") -and !(Test-Path "$r\plan")) 'preflight'
    Select-Project $r live $selection
    Run-Image duplicate $loader $r ("1`n"+$selection) 2 ''
    Run-Image mismatched $loader $r ("0`n"+$selection.Replace("10`n","9`n")) 2 ''
    $otherDir="$out\watch"
    Copy-Input $r $otherDir source
    New-Extras $otherDir watch
    Select-Project $otherDir watch ($selection.Replace("10`n","9`n"))
    $log.after=Get-Identity "$r\source"
    Confirm-Condition ($log.after -ceq $prior.first.source) 'unchanged'
}
$selection="7`n8`n10`n11`n13`n14`n28`n29`n"
Open-Pulse $Run
try{
    Confirm-Condition ((Get-Identity $parent) -eq '589f028c22b817a698da149dbb40060dc6b446500210c7024649ccee48468fa3') 'parent'
    if($Ship){Test-Ship}else{Test-Bridge}
    $log.ok=$true
}catch{Stop-Pulse $_;throw}finally{Close-Run}
