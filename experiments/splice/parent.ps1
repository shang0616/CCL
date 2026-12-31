param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
# Falsification after v03. Same-length parent substitutions, same request and
# offer. Compare an approval that inherits context with an independent literal
# replacement from the full-build input. Test the product comparison separately.
# Expect signatures (sparse allowed, literal conflict, wrong binary):
# clean 100, outside 110, inside 111, sibling 101 (the last check is external).
# Only a comparison against the independently retained product sees the sibling.
Open-Splice $Run
try{
    Use-Stage $Build
    $e=Get-Content "$repo\v02\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $control=Get-Content "$repo\v04\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $known=[IO.File]::ReadAllBytes("$homeDir\target\splice\v04\newMeter\add\002")
    Confirm-Condition ((Get-Digest $known) -ceq $control.states['newMeter-before']['add/002']) 'retained control'
    $length=[BitConverter]::GetBytes($known.Length)[0..2]
    $whole=[byte[]](@(83,68,49,2,3,31,1,0,0,0)+$length+$length+$known)
    $log.complete=[Convert]::ToBase64String($whole)
    $log.products=[ordered]@{}
    $text=$utf8.GetString((Source-Bytes 1))
    $route=Get-Route 2
    $route[4]=2;$route[5]=3
    foreach($case in 'clean','outside','inside','sibling'){
        $src=$text
        if($case -eq 'outside'){$src=$text.Replace('if count!=16','if count!=15')}
        if($case -eq 'inside'){$src=$text.Replace('size>=60','size>=61')}
        $conflict=$case -in 'outside','inside'
        foreach($method in 'sparse','literal'){
            $d="$out\$case-$method"
            Set-Inputs $d 2 ($utf8.GetBytes($src))
            if($case -eq 'sibling'){
                $other=[IO.File]::ReadAllText("$d\unit\004")
                [IO.File]::WriteAllText("$d\unit\004",$other.Replace('q<=8','q<=7'))
            }
            [IO.File]::WriteAllBytes("$d\order",$route)
            [IO.File]::WriteAllBytes("$d\delta",[Convert]::FromBase64String($e.deltas.limitEdit))
            if($method -eq 'sparse'){
                [IO.File]::WriteAllBytes("$d\proof",[Convert]::FromBase64String($e.limit))
                Step-Job $d "$case-sparse" 2 1 11 -parentRev 2
                $pe=[IO.File]::ReadAllBytes("$d\built")
                $log.products[$case]=[Convert]::ToBase64String($pe)
                [IO.File]::WriteAllBytes("$d\proof",$whole)
                Step-Job $d "$case-check" 2 4 $(if($case -eq 'inside'){8}else{12}) -parentRev 2
            }else{
                [IO.File]::WriteAllBytes("$d\proof",$whole)
                Step-Job $d "$case-literal" 2 1 $(if($conflict){6}else{11}) -parentRev 2
                if(!$conflict){Confirm-Condition ((Get-Identity "$d\built") -ceq (Get-Digest $pe)) 'same within pair'}
            }
        }
        Confirm-Condition (((Get-Digest $pe) -cne $control.images.newMeter) -eq ($case -in 'inside','sibling')) 'full external comparison'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
