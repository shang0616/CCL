param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
Open-Stride $Run
try{
    Use-Stride $Build
    $a=New-Trial normal
    Invoke-Relay normal $a '641 1 4 3 5 5 9 1 2'
    Confirm-First $a
    $m=New-Trial manual
    foreach($i in 1..3){
        Call-Lab "ask$i" agent $m "2`n"
        $wake=($log.calls["ask$i"].stdout.Split("`n")|Where-Object {$_ -like '-1 *'})
        Call-Lab "bill$i" meter $m "$wake`n"
        Call-Lab "ack$i" judge $m $log.calls["bill$i"].stdout 0 "643 $i`n"
    }
    Call-Lab finish agent $m "2`n"
    Confirm-First $m
    Save-Slots $m manual
    Check-Set (Get-Inventory "$a\w") (Get-Inventory "$m\w") 'same effects'
    $p=New-Trial shuffled $scope @($second,$first,$other)
    Invoke-Relay shuffled $p '641 1 4 3 5 5 9 1 2'
    Confirm-First $p
    $b=New-Trial reverse "641 51 3 8 $two 3 3 $one 3 3`n" @($other,$second,$first)
    Invoke-Relay reverse $b '641 1 4 3 5 5 9 1 2'
    $all=1..4|ForEach-Object {"$($_+70) 3 1 4 1 2 3 4 5 17"}
    $policy="641 65 7 8 "+(($all|ForEach-Object {"$_ 3 3"}) -join ' ')+"`n"
    $fixtures=$all|ForEach-Object {"$_ 2 1 2 3 4 5 17";"$_ 1 1 2 3 4 5 17"}
    $d=New-Trial full $policy $fixtures
    Invoke-Relay full $d '641 1 4 8 0 12 74 3 2'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
