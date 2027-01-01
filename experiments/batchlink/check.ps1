param([Parameter(Mandatory)][string]$Run,[string]$From='v02',[string]$Build='b01')
. "$PSScriptRoot\support.ps1"
Open-BatchLink $Run
try{
    Connect-Actors $Build
    Confirm-Condition ($From -cmatch '^v\d\d$') 'execution name'
    $exec=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $exec.ok 'execution'
    $epoch=30
    foreach($name in 'digits','sum'){
        foreach($mode in 0,1){
            $key="$name-$mode"
            $epoch++
            $d="$out\$key"
            foreach($f in 'order','bundle','reply'){Copy-Input "$homeDir\target\batchlink\$From\$key" $d $f}
            Check-Set (Get-Inventory $d) $exec.states[$key] 'reply handoff'
            Invoke-Actor check $key $d $epoch
            Confirm-Condition ($log.calls[$key].stdout.StartsWith("753`n")) 'conditional reply'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
