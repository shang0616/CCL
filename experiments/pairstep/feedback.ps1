param([Parameter(Mandatory)][string]$Run,[string]$Build='b02')
. "$PSScriptRoot\support.ps1"
Open-PairStep $Run
try{
    Get-Owner $Build
    $models=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition ($models.ok -and $models.owner -ceq 'b01') 'sealed models'
    $names='roots','other','swap','loss','recent','stale'
    foreach($kind in 'normal','reverse'){
        $d="$out\$kind"
        New-Folder "$d\model"
        foreach($i in 0..5){
            $k=if($kind -eq 'normal'){$i}else{5-$i}
            [IO.File]::WriteAllText(("$d\model\{0:d3}" -f $i),$models.calls[$names[$k]].stdout)
        }
        $log.states[$kind]=Get-Inventory $d
        Run-Image $kind "$owner\choose\linked.exe" $d "780`n"
        Check-Set (Get-Inventory $d) $log.states[$kind] 'fixed'
    }
    $w=[int[]]$log.calls.normal.stdout.TrimEnd().Split("`n")
    Confirm-Condition ($log.calls.reverse.stdout -ceq $log.calls.normal.stdout -and $w[0] -eq 782 -and $w[1] -eq 4) 'experiment'
    $e=$w[2..5]
    foreach($x in $e){Confirm-Condition ($x -ge 0 -and $x -lt 8) 'event'}
    $seq=($e -join "`n")+"`n"
    $d="$out\normal"
    foreach($k in ($names+@('observer'))){
        $exe="$homeDir\target\pairstep\b01\$k\linked.exe"
        Confirm-Condition ((Get-Identity $exe) -ceq $models.images[$k]) 'closed program'
        New-Folder "$out\actual\$k"
        Run-Image "$k-live" $exe "$out\actual\$k" "1`n$seq"
        $a=[int[]]$log.calls["$k-live"].stdout.TrimEnd().Split("`n")
        Confirm-Condition ($a.Count -eq 8) 'raw receipt'
        $public=($a[1,3,5,7] -join "`n")+"`n"
        $msg="781`n1`n"+$seq+$public
        Run-Image $k "$owner\choose\linked.exe" $d $msg
        $answer=[int[]]$log.calls[$k].stdout.TrimEnd().Split("`n")
        if($answer[0] -eq 783){
            $at=$answer[1]
            Confirm-Condition ($at -ge 0 -and $at -lt 4) 'one saved field'
            $extra="$at`n$($a[2*$at])`n"
            Run-Image "$k-audit" "$owner\choose\linked.exe" $d ($msg+$extra)
            if($k -eq 'roots'){
                $deny="781`n0`n"+$seq+$public
                Run-Image limited "$owner\choose\linked.exe" $d $deny
                Run-Image unasked "$owner\choose\linked.exe" $d ($deny+$extra) 0 "785`n"
                Run-Image misbound "$owner\choose\linked.exe" $d ($msg+"$(($at+1)%4)`n$($a[2*$at])`n") 0 "785`n"
            }
        }else{Confirm-Condition ($answer[0] -eq 784) 'decision'}
    }
    Check-Set (Get-Inventory $d) $log.states.normal 'fixed'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
