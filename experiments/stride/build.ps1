param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Stride $Run
try{
    Build-Lab
    $r=New-Trial first
    Call-Lab inspect agent $r "0`n" 0 "641 0 0 0 8 0 0 0 0`n"
    Save-Slots $r clean
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
