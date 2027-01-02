param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v03')
. "$PSScriptRoot\support.ps1"
Open-Fetch $Run
function Edit-Cell($f,$i,$value){
    $old=[IO.File]::ReadAllBytes($f)
    Confirm-Condition ($old[$i] -ne $value) 'no edit'
    $old[$i]=$value
    [IO.File]::WriteAllBytes($f,$old)
}
try{
    Get-Actors $Build
    $previous=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($tag in 'same','budget','shift','future','stale','cancel','late','source','aligned','hole','trailing','absent','marker','unknown'){
        $name=switch($tag){
            same {'early'}
            cancel {'stop'}
            late {'stop'}
            default {'branch'}
        }
        $key=if($tag -eq 'marker'){'branch-start'}else{"$name-retry"}
        $d="$out\$tag"
        $map=$previous.states[$key]
        foreach($k in $map.Keys){
            if($tag -eq 'hole' -and $k -eq 'book/006'){continue}
            if($tag -eq 'marker' -and $k -eq 'bill/038'){continue}
            Copy-Input "$homeDir\target\fetch\$From\records" $d $map[$k] $k
        }
        $wire=Get-Lines $tasks[$name]
        switch($tag){
            same {Edit-Cell "$d\book\003" 9 1}
            budget {Edit-Cell "$d\book\004" 12 0}
            shift {Edit-Cell "$d\bill\006" 1 6}
            future {Edit-Cell "$d\bill\001" 16 0}
            stale {Edit-Cell "$d\book\008" 9 1}
            cancel {Edit-Cell "$d\book\004" 9 1}
            late {Edit-Cell "$d\book\010" 6 2}
            source {[IO.File]::WriteAllText("$d\source\001","81 1 0 0 1 2 3 3`n")}
            aligned {[IO.File]::WriteAllText("$d\source\001","81 1 0 0 1 3 2 2`n")}
            trailing {Copy-Input $d $d 'bill/001' 'bill/031'}
            absent {$wire=''}
            marker {$wire=Get-Lines $tasks.branch 1 7}
            unknown {Edit-Cell "$d\book\011" 9 1}
        }
        Inspect-Log $tag $d $wire ($tag -eq 'aligned')
        if($tag -eq 'marker'){
            Run-Image incomplete "$root\client\linked.exe" $d '' 0 "0 8`n"
            Check-Set (Get-Inventory $d) $log.states[$tag] 'no automatic spend'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
