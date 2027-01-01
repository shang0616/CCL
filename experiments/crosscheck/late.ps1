param([string]$Run,[string]$Build,[string]$CaptureRun)
. "$PSScriptRoot\support.ps1"
Open-Crosscheck $Run
try{
    Get-Actor $Build decide
    foreach($tag in $design.cases.Keys){
        $spec=$design.cases[$tag]
        $history=$spec[0]
        foreach($s in 0..6){
            $key="$tag-$s"
            $m=[Math]::Max($s-3,0)
            $policy=[Math]::Min($s,3)
            $d="$out\$key"
            Write-Scenario $d $history $m $policy $spec
            Copy-Input "$homeDir\target\crosscheck\$CaptureRun\$history-$m" $d memo
            Invoke-Case $key $d "732`n11`n$($spec[1])`n"
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
