param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
$baseline=Get-Content docs/evidence/pulse/v02/result.json -Raw|ConvertFrom-Json -AsHashtable
function New-Dialog($role){
    $dir="$out\$role"
    Copy-Input pulse $dir dialog.cclng i
    $plan=[IO.File]::ReadAllText("$homeDir\pulse\dialog.plan")
    if($role -eq 'watch'){$plan=$plan.Replace('m w','r w')}
    [IO.File]::WriteAllText("$dir\plan",$plan)
    Run-Image "$role-dialog" $cc $dir
    $log[$role+'Dialog']=Get-Identity "$dir\linked.exe"
    $log[$role+'Imports']=@(Read-Imports "$dir\linked.exe")
    Confirm-Condition (($log[$role+'Imports'] -join ',') -ceq ($baseline.liveImports -join ',')) 'unexpected imports'
}
function Get-Request($job,$previous){
    while(!$job.p.HasExited -and $job.timer.ElapsedMilliseconds -lt 5000){
        $message=$utf8.GetString($job.data.ToArray())
        if($message.Length -gt $previous -and $message.EndsWith("`n")){
            $last=$message.TrimEnd().Split("`n")[-1]
            if($last.Split(' ')[1] -eq '13'){return $message}
        }
        Start-Sleep -Milliseconds 3
    }
    throw "No complete request after $previous output bytes"
}
function Test-Dialog($tag,$turns,$expectedExit=0){
    $dir=New-Lab $tag
    $feed=@{"$one 1"='1 2 3 4 5 17';"$one 2"='17 2 3 4 5 1';"$two 1"='1 0 1 0 0 0'}
    if($tag -eq 'different'){$feed["$one 1"]='7 2 3 4 5 1'}
    $body=$start+"6 8`n"
    $marks=@()
    Check-Limit
    $job=New-Native $live $dir
    $stream=$job.p.StandardInput.BaseStream
    $sent=$false
    try{
        $stream.Write($utf8.GetBytes($body));$stream.Flush()
        $previous=0
        for($j=0;$j -lt $turns;$j++){
            $message=Get-Request $job $previous
            $previous=$message.Length
            $key=$message.TrimEnd().Split("`n")[-1]
            $fields=$key.Split(' ')
            $id=$fields[10..20] -join ' '
            Confirm-Condition ($fields.Count -eq 21 -and $feed.ContainsKey($id)) "unknown measurement $id"
            $marks+=@([ordered]@{out_bytes=$previous;in_bytes=$body.Length;slots=(Get-Inventory "$dir\w").Count-1;elapsed_ms=$job.timer.ElapsedMilliseconds})
            $tail=$key+' '+$feed[$id]+"`n"
            if($tag -eq 'cancel'){$tail="-1`n0 9 1`n"}
            if($tag -eq 'wrongScope'){$tail=$tail.Replace(" $one 1 "," $two 1 ")+"1 $three`n"}
            if($tag -eq 'wrongToken'){$fields[2]=[string](([int]$fields[2]+1)%256);$tail=($fields -join ' ')+' '+$feed[$id]+"`n"}
            if($tag -eq 'stale' -and $j -eq 1){$tail=$old}
            if($tag -eq 'lost'){$tail=''}
            if($tag -eq 'stop' -and $j -eq 1){$job.p.Kill();break}
            if($tag -eq 'interactive' -and $j -eq 2){$tail+=$repair}
            $body+=$tail
            $stream.Write($utf8.GetBytes($tail));$stream.Flush()
            $old=$tail
        }
        $sent=$true
    }finally{
        if(!$sent -and !$job.p.HasExited){$job.p.Kill()}
        $job.p.StandardInput.Close()
        [void](Complete-Call $job $tag $utf8.GetBytes($body))
        $log.calls[$tag].marks=$marks
        $log.calls[$tag].records=Get-Inventory "$dir\w"
    }
    $call=$log.calls[$tag]
    Confirm-Condition ($call.exit -eq $expectedExit) "$tag exit $($call.exit)"
    if($tag -eq 'interactive'){
        Check-Set $call.records $baseline.slots 'end-to-end'
        $filtered=($call.stdout.Split("`n")|Where-Object{$_ -notmatch '^\d+ 13 '}) -join "`n"
        Confirm-Condition ($filtered -ceq $baseline.calls.flow.stdout) 'feedback'
    }elseif($tag -eq 'different'){
        Confirm-Condition ($call.stdout.EndsWith("4 10 0 0 0`n") -and $call.records.Count -eq 5) 'adaptive'
    }else{
        $expected=if($tag -in 'stop','stale'){$baseline.prefix}else{[ordered]@{'000'=$baseline.slots['000'];'001'=$baseline.slots['001'];'002'=$baseline.slots['002']}}
        Check-Set $call.records $expected 'no extra write'
    }
}
Open-Pulse $Run
try{
    $script:root="$out\station"
    Confirm-Condition ((Get-Identity $parent) -eq '589f028c22b817a698da149dbb40060dc6b446500210c7024649ccee48468fa3') 'parent'
    [IO.Compression.ZipFile]::ExtractToDirectory($parent,$root)
    Run-Image build "$root\station.exe" $root "1`n" 0 $sequence
    Run-Image verify "$root\station.exe" $root "0`n" 0 $sequence
    $log.station=Get-Products "$root\bin"
    Check-Set $log.station $prior.first 'parent'
    Run-Image export "$root\station.exe" $root "2`n" 0 ((13..40|ForEach-Object{"$_`n"}) -join '')
    Test-Capsule "$root\source" "$root\src"
    New-Projects "$root\src" $out
    $cc="$root\bin\ccl.exe"
    $live="$out\live\linked.exe"
    New-Dialog live
    New-Dialog watch
    Test-Dialog interactive 3
    Test-Dialog different 2
    Test-Dialog cancel 1
    Test-Dialog wrongScope 1 2
    Test-Dialog wrongToken 1 2
    Test-Dialog stale 2 2
    Test-Dialog lost 1 2
    Test-Dialog stop 2 -1
    Run-Image replay $live "$out\stop" ("5 8 $bag`n"+$repair)
    $log.resumed=Get-Inventory "$out\stop\w"
    Check-Set $log.resumed $baseline.slots 'post kill'
    Run-Image denied "$out\watch\linked.exe" "$out\stop" "6 2`n1 $three`n" 0 "7 4`n7 4`n"
    Run-Image limits $live "$out\cancel" ("6 9`n6 0`n"+("0 9 1`n"*29)+"6 1`n") 0 ("2 5`n2 5`n"+("2 0 9 1 0 0 7 1 7 0 -1 0`n"*29)+"2 5`n")
    $log.ok=$true
}catch{Stop-Pulse $_;throw}finally{Close-Run}
