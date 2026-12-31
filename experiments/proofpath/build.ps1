param([string]$Run)
. "$PSScriptRoot\support.ps1"
Open-ProofPath $Run
try{
    Build-Lab
    $dir="$out\first"
    Set-Main $dir
    Run-Series first $dir "0 3`n1 3`n"
    Confirm-Condition ($log.calls.'first-judge'.stdout -match '662 1 3 0 0 5 12 [0-9]+ 3 ') 'different active witness'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
