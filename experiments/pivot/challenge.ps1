param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v01')
. "$PSScriptRoot\support.ps1"
Open-Pivot $Run
try{
    Get-Actors $Build
    $original=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $t=$tasks.switch
    $wire=Get-Lines $t
    $stop="0 8`n"
    $store=$original.states['switch-pivot']
    foreach($name in 'hole','program','permit','missing','partial','late','mask','receipt','serial','rollback','fork'){
        $d="$out\$name"
        foreach($k in $store.Keys){
            if(($name -eq 'hole' -and $k -eq 'book/007') -or ($name -eq 'missing' -and $k -eq 'permit') -or ($name -eq 'rollback' -and $k -eq 'book/016')){continue}
            Copy-Input "$homeDir\target\pivot\$From\records" $d $store[$k] $k
        }
        switch($name){
            program {[IO.File]::WriteAllText("$d\program",(($t.program -join ' ').Replace('2 5 5 0','1 5 5 0'))+"`n")}
            permit {[IO.File]::WriteAllText("$d\permit","71 6 16`n")}
            partial {[IO.File]::WriteAllBytes("$d\book\016",[byte[]](71,16))}
            late {
                $b=[IO.File]::ReadAllBytes("$d\book\009")
                $b[4]=1
                [IO.File]::WriteAllBytes("$d\book\009",$b)
            }
            mask {
                $b=[IO.File]::ReadAllBytes("$d\book\006")
                $b[8]=11
                [IO.File]::WriteAllBytes("$d\book\006",$b)
            }
            receipt {
                $b=[IO.File]::ReadAllBytes("$d\book\005")
                $b[7]=80
                [IO.File]::WriteAllBytes("$d\book\005",$b)
            }
            serial {
                $b=[IO.File]::ReadAllBytes("$d\book\006")
                $b[9]=5
                [IO.File]::WriteAllBytes("$d\book\006",$b)
            }
            fork {
                $b=[IO.File]::ReadAllBytes("$d\book\016")
                $b[5]=4
                [IO.File]::WriteAllBytes("$d\book\016",$b)
            }
        }
        $before=Get-Inventory $d
        $expect=if($name -eq 'rollback'){"15 9 21 15`n"}elseif($name -eq 'fork'){"16 9 21 16`n"}else{$stop}
        Run-Flow $name pivot $d '' $expect
        Check-Set $before $log.states[$name] 'unchanged'
        Run-Flow "$name-original" review $d $wire $stop
        Check-Set $before $log.states["$name-original"] 'read only'
    }
    Run-Flow aligned review "$out\fork" ($wire.Replace('71 16 1 3 2 3','71 16 1 3 2 4')) "16 7`n"
    Run-Flow none review "$out\fork" '' $stop
    Run-Flow shorter review "$out\rollback" (Get-Lines $t 1 15) "15 7`n"
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
