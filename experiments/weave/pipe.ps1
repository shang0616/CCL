# Test tap only. Relay every byte unchanged, no parsing, retries or scheduling decisions.
function Invoke-Relay($tag,$dir,$want,$mode=1){
    $jobs=@()
    $kinds='agent','meter','judge'
    $inputBytes=$utf8.GetBytes("$mode`n")
    $sent=@(0,0)
    $closed=@($false,$false)
    Confirm-Condition ($used+3 -le $cap.limits.calls) 'process budget'
    try{
        foreach($kind in $kinds){
            Check-Limit
            $jobs+=New-Native "$out\$kind\linked.exe" $dir
        }
        Send-Bytes $jobs[0] $inputBytes
        while(!$closed[1]){
            Confirm-Condition ($jobs[0].timer.ElapsedMilliseconds -lt 14000) 'relay timeout'
            for($i=0;$i -lt 2;$i++){
                if($closed[$i]){continue}
                $done=$jobs[$i].copy.IsCompleted
                $all=$jobs[$i].data.ToArray()
                $len=$all.Length-$sent[$i]
                if($len -gt 0){
                    $stream=$jobs[$i+1].p.StandardInput.BaseStream
                    $stream.Write($all,$sent[$i],$len)
                    $stream.Flush()
                    $sent[$i]+=$len
                }
                if($done){
                    $jobs[$i+1].p.StandardInput.Close()
                    $closed[$i]=$true
                }
            }
            [Threading.Thread]::Sleep(1)
        }
    }finally{
        for($i=0;$i -lt $jobs.Count;$i++){
            if(!$closed[1] -and !$jobs[$i].p.HasExited){$jobs[$i].p.Kill()}
            $key="$tag-$($kinds[$i])"
            $inputBytes=Complete-Call $jobs[$i] $key $inputBytes
            $log.calls[$key].role=$kinds[$i]
        }
        Save-Slots $dir $tag
        Remember-World $tag $dir
    }
    foreach($kind in $kinds){Confirm-Condition ($log.calls["$tag-$kind"].exit -eq 0) "$tag $kind"}
    Confirm-Condition ($log.calls["$tag-judge"].stdout.EndsWith($want+"`n")) "$tag output $($log.calls["$tag-judge"].stdout)"
}
