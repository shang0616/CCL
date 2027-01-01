param([string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Crosscheck $Run
try{
    Start-Lab
    foreach($kind in 'keep','decide'){
        $d="$out\$kind"
        Copy-Input $seed $d source
        Copy-Input footprint $d common.cclng add/000
        $ids="0`n28`n29`n"
        if($kind -eq 'keep'){
            $ids+="30`n"
            Copy-Input footprint $d capture.cclng add/001
            Copy-Input crosscheck $d keep.cclng add/002
        }else{
            Copy-Input crosscheck $d decide.cclng add/001
        }
        Copy-Input crosscheck $d "$kind.plan" recipe
        [IO.File]::WriteAllText("$d\make.ints","1`n"+$ids)
        [IO.File]::WriteAllText("$d\check.ints","0`n"+$ids)
        Compile-FirstCut $kind $d
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
