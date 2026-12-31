param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Weave $Run
try{
    Build-Lab
    $r=New-Trial first
    Call-Lab inspect agent $r "0`n"
    Confirm-Condition ($log.calls.inspect.stdout.EndsWith("653 0 0 6 0 0 0 6`n")) "initial state"
    Save-Slots $r clean
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
