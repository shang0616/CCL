param([Parameter(Mandatory)][string]$Run,[string]$Build='b01')
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\relay.ps1"
Open-Fetch $Run
try{
    Get-Actors $Build
    foreach($name in $tasks.Keys){
        $t=$tasks[$name]
        $wire=Get-Lines $t
        foreach($m in 0..3){
            $tag="$name-$m"
            $d="$out\$tag"
            New-Input $d $t $m
            Invoke-Pair $tag $d $wire
            Inspect-Log "$tag-review" $d $wire
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
