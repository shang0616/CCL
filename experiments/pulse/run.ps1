param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\probes.ps1"
. "$PSScriptRoot\interrupt.ps1"
Open-Pulse $Run
try{
    Build-Pulse
    $demo=New-Lab demo
    Run-Image flow $live $demo ($flow+$repair)
    $log.slots=Get-Inventory "$demo\w"
    Confirm-Condition ($log.slots.Count -eq 8) 'seven records'
    Compare-Steps
    Test-Offers
    Compare-Recovery
    Test-Live
    $log.ok=$true
}catch{Stop-Pulse $_;throw}finally{Close-Run}
