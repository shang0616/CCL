param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\material.ps1"
Open-FirstCut $Run
try{
    Use-FirstCut $Build
    Read-Compiler $Build
    $log.pe=[ordered]@{}
    $meter=Get-Content docs/evidence/triage/v02/result.json -Raw|ConvertFrom-Json -AsHashtable
    $reader=Get-Content docs/evidence/triage/b02/result.json -Raw|ConvertFrom-Json -AsHashtable
    foreach($k in 'meter','reader'){
        $v=if($k -eq 'meter'){-1}else{10}
        $d="$out\$k"
        Set-Project $d $v
        Stock-Image $k $d
        if($v -lt 0){Confirm-Condition ($log.pe[$k] -ceq $meter.gold[1]) 'meter'}
        else{Confirm-Condition ((Get-Identity "$out\stock-$k\linked.exe") -ceq $reader.images.trail) 'reader'}
        Copy-Input "$out\stock-$k" $d linked.exe gold
        Invoke-Review build $k $d @(2)
        Confirm-Condition ($log.calls["$k-2"].stdout.EndsWith("-1`n1`n")) 'agreement'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
