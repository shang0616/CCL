param([string]$Run,[string]$Build,[string]$Record)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\history.ps1"
Open-FirstCut $Run
try{
    Use-FirstCut $Build
    $origin="$homeDir\target\firstcut\$Record"
    $fixture="$out\fixture"
    Set-Present $fixture past5 $origin
    foreach($tag in 'scope','finalonly','bits','shared','unknown','same','denied','absent','stale','under','over','blind','stop','badref'){
        $d="$out\$tag"
        $mode=2;$epoch=11;$fee=8
        if($tag -eq 'stop'){
            Set-Present $d stop $origin
        }else{
            foreach($p in (Get-Inventory $fixture).Keys){
                if(($p -eq 'gold' -and $tag -eq 'unknown') -or ($p -eq 'copy/006' -and $tag -eq 'absent')){continue}
                Copy-Input $fixture $d $p
            }
        }
        switch($tag){
            scope {Set-Permit $d 8 1; $mode=3}
            finalonly {Set-Permit $d 8 0}
            bits {Set-Permit $d 8 1}
            shared {Set-Permit $d 8 2 1}
            same {Set-Permit $d 8 2 2 6 1}
            denied {Set-Permit $d 8 2 2 6 0}
            stale {$epoch=10}
            under {$fee=4}
            over {$fee=27}
            blind {[IO.File]::WriteAllBytes("$d\gold",[byte[]]::new(8))}
            badref {[IO.File]::WriteAllBytes("$d\copy\006",[IO.File]::ReadAllBytes("$d\now\006"))}
        }
        Invoke-Review trail $tag $d @($mode) $epoch $fee
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
