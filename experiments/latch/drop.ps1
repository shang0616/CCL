param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
# Compare two worlds that look identical to a caller after a broken output
# pipe. Failure of the report is not a test for absence of the artifact.
function Lose-Reply($dir,$tag,$kind,$wire){
    Remember-World "$tag-before" $dir
    Check-Limit
    $job=New-Native "$out\$kind\linked.exe" $dir -DropOutput
    $bytes=$utf8.GetBytes($wire)
    Send-Bytes $job $bytes
    [void](Complete-Call $job $tag $bytes)
    $log.calls[$tag].role=$kind
    $log.calls[$tag].closed=$true
    Remember-World $tag $dir
    Confirm-Condition ($log.calls[$tag].exit -eq 9 -and !$log.calls[$tag].stdout) 'expected broken pipe'
}
Open-Latch $Run
try{
    Use-Stage $Build
    foreach($mask in 11,9){
        $d="$out\loss$mask"
        Set-Case $d 1 $mask
        Set-Repair $d
        Lose-Reply $d "lost$mask" restore ''
        Invoke-Decision $d "checked$mask" 0 0
        Lose-Reply $d "cut$mask" issue (Wire 1 1)
        $state=if($mask -eq 11){12}else{9}
        Invoke-Decision $d "probe$mask" 3 $state
        if($mask -eq 11){
            # Inspection and verification are distinct rights from issuance.
            [IO.File]::WriteAllBytes("$d\grant",[byte[]]@(76,71,49,1,2,8,8))
            Invoke-Decision $d obsolete 3 2
            Invoke-Decision $d current 3 12 1 8
            Invoke-Decision $d noReissue 1 3 1 8
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
