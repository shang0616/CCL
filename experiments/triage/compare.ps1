param([string]$Run,[string]$Build,[string]$Control)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
Open-Triage $Run
try{
    Use-Triage $Build
    Read-Materials
    Read-Gold $Control
    foreach($i in 0..12){
        foreach($r in 0,1){
            $tag="unit$i-r$r"
            $d="$out\$tag"
            New-Folder $d
            Set-World $d $i $r
            $modes=if($r){0..3}else{0..4}
            Invoke-Set $tag build $d $modes
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
