param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v06')
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\restore.ps1"
Open-Ground $Run
try{
    Get-Actors $Build
    $live=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $d="$out\work"
    Restore-Frame $d 'evidence-1'
    $second=Format-Wire @(811,61,1,2,4)
    Invoke-Flow $d pending $second 1
    Inspect-Only $d missing 2 @(815)
    $third=Format-Wire @(811,61,2,3)
    Run-Image early "$root\intake\linked.exe" $d $third 0 (Format-Wire @(815))
    Check-Set (Get-Inventory $d) $log.states.pending 'early'
    Invoke-Flow $d resume (Format-Wire @(812,61,2))
    Check-Set $log.states.resume $live.states['evidence-2'] 'resume'
    Run-Image duplicate "$root\intake\linked.exe" $d $second 0 (Format-Wire @(815))
    Check-Set (Get-Inventory $d) $log.states.resume 'duplicate'
    Invoke-Flow $d built $third 2
    Check-Set $log.states.built $live.states['evidence-3'] 'materialized'
    Invoke-Flow $d reread (Format-Wire @(812,61,3))
    Check-Set $log.states.reread $log.states.built 'read'
    foreach($tag in 'resume','reread'){
        $z=if($tag -eq 'resume'){1}else{3}
        Confirm-Condition ($log.calls["$tag-inspect"].stdout -ceq (Format-Wire @(814,$z))) $tag
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
