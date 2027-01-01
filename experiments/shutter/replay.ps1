param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Shutter $Run
try{
    Connect-Shutter b01
    foreach($name in 'roots','other','swap','loss','recent','stale','observer','limited','mixed','joint'){
        $d="$out\$name"
        $who=if($name -in 'limited','mixed','joint'){'roots'}else{$name}
        Set-Fixture $d $who ([int]($name -ne 'limited'))
        if($name -in 'mixed','joint'){
            # Counterfactual tapes only, same ticket and public observations.
            $r=[IO.File]::ReadAllBytes("$d\tape")
            $swap=$utf8.GetBytes($parentRun.calls['swap-live'].stdout)
            $len=if($name -eq 'mixed'){1}else{$swap.Length}
            [Array]::Copy($swap,0,$r,14,$len)
            [IO.File]::WriteAllBytes("$d\tape",$r)
        }
        Send-Chain $name $d
        $end=switch($name){
            'observer' {"785`n"}
            'limited' {$parentRun.calls.limited.stdout}
            'other' {$parentRun.calls['other-audit'].stdout}
            'roots' {$parentRun.calls['roots-audit'].stdout}
            {$_ -in 'swap','mixed','joint'} {$parentRun.calls['swap-audit'].stdout}
            default {$parentRun.calls[$name].stdout}
        }
        Confirm-Condition ($log.calls["$name-3"].stdout -ceq $end) "$name result"
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
