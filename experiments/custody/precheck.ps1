param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Custody $Run
try{
    Connect-Custody b02
    Open-Materials
    $probes=Get-Content experiments/custody/probes.json -Raw|ConvertFrom-Json -AsHashtable
    foreach($tag in $probes.Keys){
        $d="$out\$tag"
        New-Folder $d
        [IO.File]::WriteAllText("$d\probe",$probes[$tag][0])
        Invoke-Gate $tag $d 0 768
        $expected=if($null -eq $probes[$tag][1]){"764`n6`n-1`n"}else{"769`n$($probes[$tag][1])`n"}
        Confirm-Condition ($log.calls[$tag].stdout -ceq $expected) "probe $tag"
    }
    $epoch=30
    foreach($family in 'digits','sum'){
        foreach($mode in 0,1){
            $key="$family-$mode"
            $d="$out\$key"
            $epoch++
            New-Scope $d $family $mode $epoch
            Invoke-Gate "$key-eval" $d $epoch 766
            Confirm-Condition ($log.calls["$key-eval"].stdout.StartsWith("767`n")) 'not evaluable'
            Copy-Input "$out\archive" $d $parentSets[$key].reply old
            Invoke-Gate "$key-replay" $d $epoch 763
            Confirm-Condition ($log.calls["$key-replay"].stdout.StartsWith("765`n")) 'valid archive'
        }
    }
    foreach($key in 'one','uniform','shared','alias','short','sameout'){
        $d="$out\old-$key"
        $kind=if($key -eq 'shared'){'digits-1'}elseif($key -eq 'sameout'){'sum-0'}else{'digits-0'}
        $epoch=if($kind -eq 'sum-0'){33}elseif($kind -eq 'digits-1'){32}else{31}
        Copy-Input "$out\$kind" $d policy
        Copy-Input "$out\archive" $d $attacks[$key].bundle bundle
        Copy-Input "$out\archive" $d $attacks[$key].reply old
        foreach($i in 0..23){
            $slot='{0:d3}' -f $i
            foreach($p in 'src','image'){Copy-Input "$out\$kind" $d "$p/$slot"}
        }
        Invoke-Gate "old-$key" $d $epoch 763
        Confirm-Condition ($log.calls["old-$key"].stdout.StartsWith("764`n")) 'wrong archive passed'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
