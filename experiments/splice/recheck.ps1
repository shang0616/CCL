param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
# v06 fixed the changed module only. Without changing an existing image,
# replace the sibling input alone, then read all source material from the
# retained stock build. Expect a mismatch in sibling only, then inside and
# sibling. A match on outside is insufficient to identify the full source.
Open-Splice $Run
try{
    Use-Stage $Build
    $pair=Get-Content "$repo\v06\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $ref=Get-Content "$repo\v04\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $e=Get-Content "$repo\v02\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $stock="$homeDir\target\splice\v04"
    $route=Get-Route 2
    $route[4]=2;$route[5]=3
    foreach($case in 'clean','outside','inside','sibling'){
        $original="$homeDir\target\splice\v06\$case-sparse"
        foreach($mode in 'peer','both'){
            $d="$out\$case-$mode"
            Copy-Input $original $d built
            if($mode -eq 'peer'){
                foreach($k in 'source','unit/000','unit/001','unit/003'){Copy-Input $original $d $k}
                $proof=$e.limit
            }else{
                Copy-Input "$stock\newMeter" $d source
                Copy-Input "$stock\newMeter" $d add/000 unit/000
                Copy-Input "$stock\newMeter" $d add/001 unit/001
                Copy-Input "$stock\meter" $d add/002 unit/003
                $proof=$pair.complete
            }
            Copy-Input "$stock\newMeter" $d add/003 unit/004
            Confirm-Condition ((Get-Identity "$d\unit\004") -ceq $ref.states['newMeter-before']['add/003']) 'retained sibling'
            [IO.File]::WriteAllBytes("$d\proof",[Convert]::FromBase64String($proof))
            [IO.File]::WriteAllBytes("$d\order",$route)
            $mismatch=$case -eq 'sibling' -or ($case -eq 'inside' -and $mode -eq 'both')
            Step-Job $d "$case-$mode" 2 4 $(if($mismatch){8}else{12}) -parentRev 2
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
