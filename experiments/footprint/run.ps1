param([string]$Run,[string]$Build,[string]$History)
. "$PSScriptRoot\support.ps1"
Open-Footprint $Run
try{
    Use-Images $Build
    if(!$History){$log.records=[ordered]@{}}
    foreach($tag in $worlds.Keys){
        foreach($m in 0..6){
            $key="$tag-$m"
            $d="$out\$key"
            if(!$History){
                Write-Sample $d $worlds[$tag] $m 1
                Invoke-Row $key capture $d "720`n11`n"
            }else{
                Write-Sample $d $worlds[$tag] $m 2
                Copy-Input "$homeDir\target\footprint\$History\$key" $d record
                Invoke-Row $key review $d "722`n11`n5`n"
            }
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
