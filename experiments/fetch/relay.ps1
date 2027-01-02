# Only a byte tap for two resident processes. No sampling or tick decisions.
function Invoke-Pair($tag,$d,$wire){
    Confirm-Condition ($used+2 -le $cap.limits.calls) 'pair'
    Check-Limit
    $client=New-Native "$root\client\linked.exe" $d
    $worker=New-Native "$root\worker\linked.exe" $d
    $inputBytes=$utf8.GetBytes($wire)
    $sent=0
    $closed=$false
    try{
        Send-Bytes $client $inputBytes
        $stream=$worker.p.StandardInput.BaseStream
        while(!$closed){
            Confirm-Condition ($client.timer.ElapsedMilliseconds -lt 12000) 'pipe stalled'
            $done=$client.copy.IsCompleted
            $all=$client.data.ToArray()
            if($all.Length -gt $sent){
                $stream.Write($all,$sent,$all.Length-$sent)
                $stream.Flush()
                $sent=$all.Length
            }
            if($done){
                $worker.p.StandardInput.Close()
                $closed=$true
            }else{[Threading.Thread]::Sleep(1)}
        }
    }finally{
        if(!$closed){
            foreach($job in $client,$worker){if(!$job.p.HasExited){$job.p.Kill()}}
        }
        $wireOut=Complete-Call $client "$tag-client" $inputBytes
        [void](Complete-Call $worker "$tag-worker" ([byte[]]$wireOut[0..($sent-1)]))
        Save-Frame $d $tag
    }
    foreach($role in 'client','worker'){Confirm-Condition ($log.calls["$tag-$role"].exit -eq 0) "$tag $role"}
    Confirm-Condition ($log.calls["$tag-worker"].stdout -cmatch '\d+ 7\n$') "unfinished $tag"
}
