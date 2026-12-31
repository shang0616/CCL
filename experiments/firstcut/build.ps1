param([string]$Run)
. "$PSScriptRoot\support.ps1"
Open-FirstCut $Run
try{
    Start-Lab
    foreach($kind in 'build','trail','capture'){
        Prepare-Role $kind "$out\$kind"
        Compile-FirstCut $kind "$out\$kind"
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
