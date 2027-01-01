param([Parameter(Mandatory)][string]$Run,[string]$Build="b01")
. "$PSScriptRoot\support.ps1"
Open-Ground $Run
try{
    Get-Actors $Build
    $tasks=Get-Content experiments/ground/tasks.json -Raw|ConvertFrom-Json -AsHashtable
    foreach($name in $tasks.Keys){
        $d="$out\$name"
        New-WorldDir $d
        $t=$tasks[$name]
        $epoch=$t.init[1]
        for($i=0;$i -le $t.batches.Count;$i++){
            $tag="$name-$i"
            if(!$i){$wire=Format-Wire $t.init}
            else{$wire=Format-Wire (@(811,$epoch,($i-1))+@($t.batches[$i-1]))}
            Invoke-Flow $d $tag $wire
            $want=Format-Wire @(814,$t.expected[$i])
            Confirm-Condition ($log.calls["$tag-inspect"].stdout -ceq $want) "$tag release"
            Run-Image "$tag-direct" "$root\direct\linked.exe" $d (Format-Wire @(813,$epoch,$i)) 0 $want
            Check-Set (Get-Inventory $d) $log.states[$tag] 'unchanged'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
