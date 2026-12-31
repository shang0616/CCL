param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
Open-ProofPath $Run
try{
    Use-ProofPath $Build
    foreach($mode in 1..4){
        $label="mode$mode"
        $dir="$out\$label"
        Set-Main $dir
        Run-Series $label $dir (Request-Lines $mode 10)
        $rows=$log.calls["$label-judge"].stdout.TrimEnd().Split("`n")
        Confirm-Condition ($rows.Count -eq 10) 'all responses'
        $costs=$rows|ForEach-Object {$_.Split(' ')[5]}
        Confirm-Condition (($costs -join ',') -ceq '5,5,7,-1,1,5,5,5,5,5') 'known costs'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
