param([string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Triage $Run
try{
    Start-Lab
    foreach($kind in 'build','trail'){
        Prepare-Role $kind "$out\$kind"
        Compile-Triage $kind "$out\$kind"
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
