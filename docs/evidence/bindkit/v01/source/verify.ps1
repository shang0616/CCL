param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\apps.ps1"
Open-Bind $Run
try {
    $src="$out\kit"
    Get-Kit $src
    Add-Apps $src
    $log.sources=Get-Inventory $src
    New-Compiler $src
    Build-Apps $src
    Set-Demo $src
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
