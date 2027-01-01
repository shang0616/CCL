param([Parameter(Mandatory)][string]$Run,[string]$Build='b02')
. "$PSScriptRoot\support.ps1"
Open-Pivot $Run
try{
    Get-Actors $Build
    foreach($name in $tasks.Keys){
        $t=$tasks[$name]
        $wire=Get-Lines $t
        $count=$t.inputs.Count
        foreach($k in 'pivot','full','need'){
            $tag="$name-$k"
            $d="$out\$tag"
            New-Input $d $t
            Run-Flow $tag $k $d $wire
            $response=$log.calls[$tag].stdout
            Confirm-Condition ($response.Contains("$count 9 ") -and $log.states[$tag].PSBase.Count -eq 3+$count) $tag
            if($k -ne 'pivot'){
                Check-Set $log.states[$tag] $log.states["$name-pivot"] $tag
                Confirm-Condition (($response -replace '\d+ 9 \d+ 0\n$','') -ceq ($log.calls["$name-pivot"].stdout -replace '\d+ 9 \d+ 0\n$','')) 'effect'
            }
        }
        $d="$out\$name-pivot"
        Run-Flow "$name-review" review $d $wire "$count 7`n"
        Check-Set $log.states["$name-review"] $log.states["$name-pivot"] 'read only'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
