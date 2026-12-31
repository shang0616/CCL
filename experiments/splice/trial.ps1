param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
Open-Splice $Run
try{
    Use-Stage $Build
    $log.deltas=[ordered]@{}
    $log.products=[ordered]@{}
    $prev=Get-Content docs/evidence/latch/v01/result.json -Raw|ConvertFrom-Json -AsHashtable
    $want=@('',$target.images.live,$target.images.meter,$prev.images.issue,$log.images.issue)
    foreach($job in 1..4){
        $a="$out\work$job"
        $b="$out\direct$job"
        $src=Source-Bytes $job
        if($job -eq 1){$delta=Make-Delta author (Read-Old) $src 31}
        if($job -ge 3){$delta=Make-Delta "copy$job" $src $src ($job+25)}
        Set-Inputs $a $job
        Set-Inputs $b $job
        [IO.File]::WriteAllBytes("$a\delta",$delta)
        foreach($d in $a,$b){[IO.File]::WriteAllBytes("$d\proof",(Get-Approval $job))}
        Step-Job $a "inspect$job" $job 0 0
        Step-Job $a "issue$job" $job 1 11
        Step-Job $a "verify$job" $job 4 12
        Step-Job $a "recheck$job" $job 1 10
        Step-Job $b "direct$job" $job 3 11
        $pe=[IO.File]::ReadAllBytes("$a\built")
        $log.products["$job"]=[Convert]::ToBase64String($pe)
        Confirm-Condition ((Get-Digest $pe) -ceq $want[$job] -and (Get-Identity "$b\built") -ceq $want[$job]) 'identity'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
