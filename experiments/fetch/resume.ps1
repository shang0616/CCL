param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v01')
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\relay.ps1"
function Check-Handoff($actual,$old){
    $map=@{};foreach($key in $old.Keys){$map[$key]=$old[$key]}
    foreach($key in $old.Keys){
        if($key -match '^bill/(\d+)$'){
            $index=[int]$Matches[1]
            $map['bill/{0:d3}' -f ($index+32)]=Get-Digest ([byte[]]@(($index+1)))
        }
    }
    Check-Set $actual $map 'same bytes plus notifications'
}
Open-Fetch $Run
try{
    Get-Actors $Build
    $live=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($case in @(@('early',3,4),@('late',3,4),@('branch',1,7),@('stop',1,3))){
        $name,$mode,$cut=$case
        $t=$tasks[$name]
        $d="$out\$name"
        New-Input $d $t $mode
        Invoke-Pair "$name-start" $d (Get-Lines $t 1 $cut)
        Invoke-Pair "$name-retry" $d (Get-Lines $t $cut)
        Check-Handoff $log.states["$name-retry"] $live.states["$name-$mode"]
        Inspect-Log "$name-check" $d (Get-Lines $t)
    }
    # A committed ticket with no worker and no bill. Stop before any relay.
    $t=$tasks.branch
    $d="$out\orphan"
    New-Input $d $t 1
    Run-Image orphan "$root\client\linked.exe" $d (Get-Lines $t 1 2) 0 "1`n2`n102`n"
    Save-Frame $d orphan
    Inspect-Log unfilled $d (Get-Lines $t 1 2) $false
    Invoke-Pair resume $d (Get-Lines $t 2)
    Check-Handoff $log.states.resume $live.states['branch-1']
    Inspect-Log filled $d (Get-Lines $t)
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
