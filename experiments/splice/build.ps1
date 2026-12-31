param([string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Splice $Run
try{
    Build-Stage
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
