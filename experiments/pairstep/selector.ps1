param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-PairStep $Run
try{
    Start-Lab
    $dir="$out\choose"
    Copy-Input $seed $dir source
    Copy-Input pairstep $dir product.cclng add/000
    Copy-Input pairstep $dir choose.cclng add/001
    Copy-Input pairstep $dir choose.plan recipe
    [IO.File]::WriteAllText("$dir\make.ints","1`n28`n29`n")
    [IO.File]::WriteAllText("$dir\check.ints","0`n28`n29`n")
    Compile-FirstCut choose $dir
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
