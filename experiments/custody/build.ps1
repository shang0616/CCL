param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Custody $Run
try{
    Start-Lab
    $d="$out\gate"
    Copy-Input $seed $d source
    Copy-Input rebind $d search.cclng add/000
    Copy-Input batchlink $d chain.cclng add/001
    Copy-Input custody $d eval.cclng add/002
    Copy-Input custody $d gate.cclng add/003
    Copy-Input custody $d gate.plan recipe
    $ids="0`n28`n28`n29`n29`n30`n31`n"
    [IO.File]::WriteAllText("$d\make.ints","1`n"+$ids)
    [IO.File]::WriteAllText("$d\check.ints","0`n"+$ids)
    Compile-FirstCut gate $d
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
