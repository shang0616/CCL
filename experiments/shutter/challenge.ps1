param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Shutter $Run
try{
    Connect-Shutter b01
    $errors=[ordered]@{epoch=2;slot=2;events=2;short=1;trailing=3;revoked=6;index=6;count=5;seat=5;extra=5}
    foreach($name in $errors.Keys){
        $d="$out\$name"
        Set-Fixture $d roots ([int]($name -ne 'revoked'))
        $r=[IO.File]::ReadAllBytes("$d\tape")
        $q=[int[]]$parentRun.calls.roots.stdout.TrimEnd().Split("`n")
        switch($name){
            epoch {$r[2]--}
            slot {$r[3]--}
            events {$r[6]=50}
            short {$r=$r[0..($r.Length-2)]}
            trailing {$r+=[byte]10}
            index {$q[1]=1}
            count {$q[2]=1}
            seat {$q[5]=0}
            extra {$q+=0}
        }
        [IO.File]::WriteAllBytes("$d\tape",[byte[]]$r)
        $log.states[$name]=Get-Inventory $d
        Run-Image $name "$root\guard\linked.exe" $d (($q -join "`n")+"`n") 0 "799`n$($errors[$name])`n"
        Check-Set (Get-Inventory $d) $log.states[$name] 'stationary'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
