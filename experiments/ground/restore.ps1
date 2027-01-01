# External owner, copy the exact earlier version, never mutate its records.
function Restore-Frame($d,$frame,$omit=''){
    New-WorldDir $d
    $map=$live.states[$frame]
    foreach($p in $map.Keys){
        if($p -cne $omit){Copy-Input "$homeDir\target\ground\$From\records" $d $map[$p] $p}
    }
    if(!$omit){Check-Set (Get-Inventory $d) $map $frame}
}
function Patch-Bytes($p,$edits){
    $b=[IO.File]::ReadAllBytes($p)
    foreach($i in $edits.Keys){$b[$i]=$edits[$i]}
    [IO.File]::WriteAllBytes($p,$b)
}
function Inspect-Only($d,$tag,$k,$want){
    $before=Get-Inventory $d
    Save-Frame $d $tag
    Run-Image $tag "$root\inspect\linked.exe" $d (Format-Wire @(813,61,$k)) 0 (Format-Wire $want)
    Check-Set (Get-Inventory $d) $before $tag
    Save-Frame $d $tag
}
