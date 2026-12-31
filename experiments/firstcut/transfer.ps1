param([string]$Run,[string]$Build,[string]$Record)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\history.ps1"
Open-FirstCut $Run
try{
    Use-FirstCut $Build
    foreach($tag in 'past0','past1','past2','past3','past4','past5','past6','past7','jump','link','mask','double'){
        $d="$out\$tag"
        Set-Present $d $tag "$homeDir\target\firstcut\$Record"
        Invoke-Review trail $tag $d (0..4)
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
