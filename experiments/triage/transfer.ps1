param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
. "$PSScriptRoot\trails.ps1"
Open-Triage $Run
try{
    Use-Triage $Build
    foreach($i in 0..7){
        $d="$out\trail$i"
        New-Folder $d
        Set-Trail $d $i
        Invoke-Set "trail$i" trail $d (0..4)
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
