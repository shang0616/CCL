param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
Open-Stride $Run
try{
    Use-Stride $Build
    # Fixed code, new IDs, non-default device projections. Change only input to meter.
    $x='593 6 1 2 2 40 4 20 6 7'
    $y='712 9 2 1 0 0 0 -1 0 1'
    $plan="641 167 93 4 $x 3 3 $y 3 3`n"
    $moreX="$x 2 1 2 7 8 9 5"
    $moreY="$y 2 1 0 -1 0 1 0"
    $sameX="$x 1 6 4 3 2 1 2"
    $sameY="$y 1 0 0 0 0 0 0"
    $firstLab=New-Trial fit $plan @($moreY,$sameY,$moreX,$sameX)
    Invoke-Relay fit $firstLab '641 1 4 2 2 4 712 9 1'
    $secondLab=New-Trial differX $plan @($moreY,$sameY,$moreX,"$x 1 1 2 7 8 9 5")
    Invoke-Relay differX $secondLab '641 1 4 3 1 5 593 6 2'
    $thirdLab=New-Trial differY $plan @($moreY,"$y 1 1 0 1 0 1 0",$moreX,$sameX)
    Invoke-Relay differY $thirdLab '641 1 4 3 1 5 712 9 2'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
