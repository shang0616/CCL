param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Bind $Run
try {
    $src="$out\kit"
    Get-Kit $src
    $log.sources=Get-Inventory $src
    New-Compiler $src
    $app=Invoke-Link pure "0 2`n" @("fn twice(x: I64) -> I64:`n    return x+x`n","fn main():`n    print(twice(21))`n")
    $null=Invoke-Native $app $src run
    Confirm-Condition ($log.calls.run.stdout.Trim() -ceq '42') 'pure'
    $app=Invoke-Link files "2 1`nr input 0`nw reply 0`n" @("fn main():`n    var b = 0..6`n    let n = slotio(0,0,mut b,0)`n    print(slotio(1,1,mut b,n))`n")
    Write-Input "$src\input" 'OK'
    $null=Invoke-Native $app $src copy
    Confirm-Condition ((Get-Identity "$src\reply") -ceq (Get-Identity "$src\input")) 'copy'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
