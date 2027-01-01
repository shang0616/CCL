param([string]$Run,[string]$Build,[string]$CaptureRun)
. "$PSScriptRoot\support.ps1"
Open-Crosscheck $Run
try{
    if(!$CaptureRun){
        $log.memos=[ordered]@{}
        Get-Actor $Build keep
    }else{Get-Actor $Build decide}
    foreach($name in $design.histories.Keys){
        foreach($m in 0..3){
            $key="$name-$m"
            $d="$out\$key"
            if(!$CaptureRun){
                Write-Scenario $d $name $m
                Invoke-Case $key $d "730`n11`n" $true
            }else{
                Write-Scenario $d $name $m 3
                Copy-Input "$homeDir\target\crosscheck\$CaptureRun\$key" $d memo
                Invoke-Case $key $d "732`n11`n-1`n"
            }
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
