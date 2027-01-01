param([Parameter(Mandatory)][string]$Run,[string]$Build='b02')
. "$PSScriptRoot\support.ps1"
Open-Pivot $Run
try{
    Get-Actors $Build
    foreach($name in 'all','deep','root'){
        $g=@(255,8,32,31)
        if($name -eq 'deep'){$g[1]=1}
        if($name -eq 'root'){$g=@(255,8,8,7)}
        for($i=$g[1];$i -lt $g[2];$i++){
            if($name -eq 'all'){$g+=@(1,($i-1),(($i-8)%8),0)}
            else{$g+=@(4,($i-1),($i-1),0)}
        }
        $t=@{program=$g;permit=@(255,$g[3],64)}
        $wire="255 1 3 0 255 1`n"
        for($i=2;$i -le 64;$i++){
            $j=($i-2)%$g[1]
            $op=if($i%13 -eq 0){2}else{1}
            $value=if($op -eq 2){0}else{($i*59)%251}
            $line="255 $i $op $j $i $value`n"
            $wire+=$line
        }
        $wire+=$line+"255 65 1 0 65 1`n"
        foreach($role in 'pivot','full','need'){
            $tag="$name-$role"
            $d="$out\$tag"
            New-Input $d $t
            Run-Flow $tag $role $d $wire
            Confirm-Condition ($log.calls[$tag].stdout.Contains("64 9 ") -and $log.states[$tag].PSBase.Count -eq 67) $tag
            Check-Set $log.states[$tag] $log.states["$name-pivot"] 'equivalent'
        }
        $d="$out\$name-pivot"
        Run-Flow "$name-review" review $d $wire "64 7`n"
        Run-Flow "$name-restart" pivot $d ''
        Check-Set $log.states["$name-restart"] $log.states["$name-pivot"] 'full restore'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
