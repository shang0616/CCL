param([string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Footprint $Run
try{
    Start-Lab
    foreach($kind in 'capture','review'){
        $d="$out\$kind"
        Copy-Input $seed $d source
        Copy-Input footprint $d common.cclng add/000
        Copy-Input footprint $d "$kind.cclng" add/001
        Copy-Input footprint $d "$kind.plan" recipe
        [IO.File]::WriteAllText("$d\make.ints","1`n0`n28`n29`n")
        [IO.File]::WriteAllText("$d\check.ints","0`n0`n28`n29`n")
        Compile-FirstCut $kind $d
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
