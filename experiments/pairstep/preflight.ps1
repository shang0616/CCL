param([Parameter(Mandatory)][string]$Run,[string]$Build='b01')
. "$PSScriptRoot\support.ps1"
Open-PairStep $Run
try{
    Get-Owner $Build
    foreach($spec in 'roots roots roots 0','other other other 0','swap swap swap 0','loss loss loss 0','recent recent recent 1','stale stale stale 1',
                     'equal roots other 0','mirror roots swap 0','forget roots loss 0','short recent stale 1','adapter roots observer 0','wrongtask roots roots 1',
                     'changed observer observer 0','hole roots roots 0','divzero roots roots 0','truncated roots roots 0','wrongrole roots roots 2'){
        $key,$src,$dst,$mode=$spec.Split(' ')
        $d="$out\$key"
        Copy-Input $owner $d shell
        Copy-Input "$owner\$src" $d a program
        Copy-Input "$owner\$dst" $d linked.exe image
        if($key -in 'hole','divzero'){
            $bad=if($key -eq 'hole'){'(x+)'}else{'(y/0)'}
            [IO.File]::WriteAllText("$d\program",[IO.File]::ReadAllText("$owner\shell").Replace('?',$bad))
        }
        if($key -eq 'truncated'){
            $b=[IO.File]::ReadAllBytes("$d\image")
            $at=([int[]]$log.calls.roots.stdout.TrimEnd().Split("`n"))[2]+33
            [IO.File]::WriteAllBytes("$d\image",[byte[]]$b[0..($at-1)])
        }
        Test-Pair $key $d $mode
        $expect=@{changed=3;hole=4;divzero=4;truncated=6;wrongrole=1}
        if($expect.ContainsKey($key)){
            Confirm-Condition ($log.calls[$key].stdout -ceq "774`n$($expect[$key])`n") "rejection $key"
        }else{
            $v=[int[]]$log.calls[$key].stdout.TrimEnd().Split("`n")
            Confirm-Condition ($v[0] -eq 771 -and $v[1] -eq [int]($src -eq $dst)) "comparison $key"
            if($src -eq $dst){Confirm-Condition ($v[5] -eq 0) "translation $key"}
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
