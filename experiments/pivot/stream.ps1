param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v01')
. "$PSScriptRoot\support.ps1"
Open-Pivot $Run
try{
    Get-Actors $Build
    $baseRun=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $d="$out\duplex"
    $t=$tasks.switch
    New-Input $d $t
    $wire=Get-Lines $t
    $expected=$baseRun.calls['switch-pivot'].stdout
    $rows=$expected.Split("`n")
    $log.arrivals=@()
    Check-Limit
    $job=New-Native "$root\pivot\linked.exe" $d
    $prefix=''
    $sent=''
    try{
        foreach($row in $wire.TrimEnd().Split("`n")){
            $bytes=$utf8.GetBytes($row+"`n")
            $sent+=$row+"`n"
            $job.p.StandardInput.BaseStream.Write($bytes)
            $job.p.StandardInput.BaseStream.Flush()
            $prefix+=$rows[$log.arrivals.Count]+"`n"
            while(!$job.p.HasExited -and $job.data.Length -lt $prefix.Length -and $job.timer.ElapsedMilliseconds -lt 8000){
                Start-Sleep -Milliseconds 2
            }
            Confirm-Condition (!$job.p.HasExited -and $utf8.GetString($job.data.ToArray()) -ceq $prefix) 'reply before next event'
            $log.arrivals+=,@($sent.Length,$prefix.Length,$job.timer.ElapsedMilliseconds)
        }
    }finally{
        $job.p.StandardInput.Close()
        [void](Complete-Call $job duplex $utf8.GetBytes($sent))
        Save-Frame $d duplex
    }
    Confirm-Condition ($log.calls.duplex.exit -eq 0 -and $log.calls.duplex.stdout -ceq $expected) 'duplex'
    Check-Set $log.states.duplex $baseRun.states['switch-pivot'] 'stream'
    $d="$out\loss"
    New-Input $d $t
    Run-Flow prior pivot $d (Get-Lines $t 1 5)
    Check-Limit
    $job=New-Native "$root\pivot\linked.exe" $d -DropOutput
    $bytes=$utf8.GetBytes((Get-Lines $t 6 6))
    Send-Bytes $job $bytes
    [void](Complete-Call $job lost $bytes)
    Save-Frame $d lost
    Confirm-Condition ($log.calls.lost.exit -ne 0 -and $log.states.lost.PSBase.Count -eq 9) 'after write'
    Run-Flow retry pivot $d (Get-Lines $t 6 6)
    Check-Set $log.states.retry $log.states.lost 'no double action'
    Confirm-Condition ($log.calls.retry.stdout.StartsWith("6 2 2 81 6`n")) 'retry'
    Run-Flow finish pivot $d (Get-Lines $t 7)
    Check-Set $log.states.finish $baseRun.states['switch-pivot'] 'complete'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
