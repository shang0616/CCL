param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-BatchLink $Run
try{
    Start-Lab
    foreach($kind in 'draft','check'){
        $d="$out\$kind"
        Copy-Input $seed $d source
        Copy-Input rebind $d search.cclng add/000
        Copy-Input batchlink $d chain.cclng add/001
        Copy-Input batchlink $d "$kind.cclng" add/002
        Copy-Input batchlink $d "$kind.plan" recipe
        $ids="0`n0`n1`n28`n28`n29`n30`n"
        [IO.File]::WriteAllText("$d\make.ints","1`n"+$ids)
        [IO.File]::WriteAllText("$d\check.ints","0`n"+$ids)
        Compile-FirstCut $kind $d
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
