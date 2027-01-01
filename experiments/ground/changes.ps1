param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v06')
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\restore.ps1"
Open-Ground $Run
try{
    Get-Actors $Build
    $live=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($name in 'hidden','cycle','omitted','truth','rawonly','gap','stale','alternate','joint','contrary'){
        $d="$out\$name"
        $omit=if($name -eq 'gap'){'view/003'}else{''}
        Restore-Frame $d 'evidence-6' $omit
        $want=@(815)
        $k=6
        switch($name){
            hidden {Patch-Bytes "$d\view\001" @{6=0}}
            cycle {Patch-Bytes "$d\table" @{29=2;31=2}}
            omitted {Patch-Bytes "$d\table" @{61=0;63=0}}
            truth {Patch-Bytes "$d\view\000" @{7=2}}
            rawonly {Patch-Bytes "$d\raw\001" @{3=1;4=0}}
            stale {$k=5}
            alternate {Patch-Bytes "$d\table" @{63=4};$want=@(814,1)}
            joint {
                Patch-Bytes "$d\raw\001" @{3=1;4=0}
                Patch-Bytes "$d\view\000" @{3=1;4=2;6=0;7=1;14=0}
                $want=@(814,1)
            }
            contrary {
                Patch-Bytes "$d\raw\006" @{3=3}
                [IO.File]::WriteAllBytes("$d\view\005",[byte[]](83,61,6,3,10,2,0,1,0,1,0,0,1,0))
                $want=@(814,2)
            }
        }
        Inspect-Only $d $name $k $want
        if($name -eq 'hidden'){
            Run-Image blocked "$root\intake\linked.exe" $d (Format-Wire @(811,61,6,0)) 0 (Format-Wire @(815))
            Check-Set (Get-Inventory $d) $log.states[$name] 'blocked'
        }
    }
    $rejected=[ordered]@{invalid=@(811,61,6,0,8);epoch=@(811,60,6,0);duplicate=@(811,61,5,3);head=@(810,7,1,2,1,0,0,0,0)}
    foreach($name in $rejected.Keys){
        $d="$out\$name"
        if($name -eq 'head'){New-WorldDir $d}else{Restore-Frame $d 'evidence-6'}
        $before=Get-Inventory $d
        Invoke-Flow $d $name (Format-Wire $rejected[$name])
        Check-Set $log.states[$name] $before $name
        foreach($role in $roles[1..3]){
            Confirm-Condition ($log.calls["$name-$role"].stdout -ceq (Format-Wire @(815))) "$name $role"
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
