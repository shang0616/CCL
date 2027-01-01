param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Rebind $Run
try{
    Start-Lab
    $d="$out\lab"
    Copy-Input $seed $d source
    Copy-Input rebind $d search.cclng add/000
    Copy-Input rebind $d lab.plan recipe
    [IO.File]::WriteAllText("$d\make.ints","1`n0`n28`n")
    [IO.File]::WriteAllText("$d\check.ints","0`n0`n28`n")
    Compile-FirstCut lab $d
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
