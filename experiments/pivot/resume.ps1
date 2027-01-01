param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v01')
. "$PSScriptRoot\support.ps1"
Open-Pivot $Run
try{
    Get-Actors $Build
    $baseRun=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($name in $tasks.Keys){
        $d="$out\$name"
        $t=$tasks[$name]
        New-Input $d $t
        $wire=Get-Lines $t
        if($name -eq 'switch'){
            $parts=$wire.TrimEnd().Split("`n")|ForEach-Object {$_+"`n"}
        }else{
            $parts=@((Get-Lines $t 1 $t.interrupt),(Get-Lines $t ($t.interrupt+1)))
        }
        $responses=''
        $i=0
        foreach($part in $parts){
            $tag="$name-$i"
            Run-Flow $tag pivot $d $part
            $responses+=$log.calls[$tag].stdout -replace '\d+ 9 \d+ \d+\n$',''
            $i++
        }
        $expected=$baseRun.calls["$name-pivot"].stdout -replace '\d+ 9 \d+ 0\n$',''
        Confirm-Condition ($responses -ceq $expected) 'restarted output'
        Check-Set (Get-Inventory $d) $baseRun.states["$name-pivot"] 'same store'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
