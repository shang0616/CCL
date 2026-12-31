param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
Open-Weave $Run
try{
    Use-Weave $Build
    foreach($pair in @(@('fifo',2,'653 2 1 5 0 0 1 5'),@('static',3,'653 1 3 3 2 0 1 3'),@('proof',1,'653 1 5 1 4 0 1 1'))){
        $name=$pair[0]
        $a=New-Trial $name
        Invoke-Relay $name $a $pair[2] $pair[1]
        Copy-Input $a $a 'bill/000' 'open/000'
        Invoke-Relay "$name-late" $a '653 1 6 0 6 0 0 0' $pair[1]
        Call-Lab "$name-repeat" agent $a "1`n"
        Check-Set $log.states["$name-late"] $log.states["$name-repeat"] 'repeat settlement'
    }
    $alt=$sensors -replace '^2 20 0$','2 20 1'
    $b=New-Trial nonzero $scope $alt
    Invoke-Relay nonzero $b '653 1 3 3 2 0 1 3'
    Copy-Input $b $b bill/000 open/000
    Invoke-Relay nonzeroLate $b '653 1 6 0 6 0 0 0'
    $c=New-Trial permuted $scope ($sensors[7..0])
    Invoke-Relay permuted $c '653 1 5 1 4 0 1 1'
    foreach($pair in @(@('tight',1),@('cheap',3))){
        $name=$pair[0]
        $a=New-Trial $name ($scope.Replace('7 6 10','7 3 10'))
        Invoke-Relay $name $a '653 1 3 0 2 0 1 3' $pair[1]
        Copy-Input $a $a bill/000 open/000
        Invoke-Relay "$name-late" $a '653 1 3 0 3 0 0 3' $pair[1]
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
