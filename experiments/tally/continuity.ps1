# Tests may reuse only identified products of the previous fresh build.
function Use-Images{
    $built=Get-Content "$repo\b02\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $built.ok 'baseline'
    $script:seed="$homeDir\target\tally\b02\seed"
    $script:cc="$seed\bin\ccl.exe"
    Confirm-Condition ((Get-Identity $cc) -ceq $base.station['ccl.exe']) 'compiler'
    foreach($kind in 'live','meter','view'){
        Copy-Input "$homeDir\target\tally\b02\$kind" "$out\$kind" linked.exe
        $log.images[$kind]=$built.images[$kind]
    }
}
function New-ArchiveProject($dest,$role){
    Copy-Input tally $dest "$role.plan" plan
    Copy-Input tally $dest "$role.cclng" a
    Copy-Input tally $dest anchor.cclng b
}
function Write-ArchivePrograms{
    foreach($kind in 'save','restore'){
        New-ArchiveProject "$out\$kind" $kind
        Compile-Lab $kind "$out\$kind"
    }
}
function Copy-FromAnchor($dir,$dest){
    foreach($k in 'w','ask','bill','end','sample'){New-Folder "$dest\$k"}
    Copy-Input $dir $dest anchor
}
function Break-Owner($dir,$tag,$request,$pattern){
    Check-Limit
    $job=New-Native "$out\live\linked.exe" $dir
    $bytes=$utf8.GetBytes($request)
    try{
        $pipe=$job.p.StandardInput.BaseStream
        $pipe.Write($bytes);$pipe.Flush()
        while(!$job.p.HasExited -and $job.timer.ElapsedMilliseconds -lt 4000){
            if($utf8.GetString($job.data.ToArray()) -match $pattern){break}
            Start-Sleep -Milliseconds 4
        }
        $alive=!$job.p.HasExited
    }finally{
        if(!$job.p.HasExited){$job.p.Kill()}
        [void](Complete-Call $job $tag $bytes)
    }
    $call=$log.calls[$tag]
    $call.killedWhileBlocked=$alive
    $call.role='live'
    Remember-World $tag $dir
    Confirm-Condition ($alive -and $call.exit -ne 0 -and $call.stdout -match $pattern) $tag
}
function Lose-Ack($dir,$wire){
    Check-Limit
    $job=New-Native "$out\meter\linked.exe" $dir -DropOutput
    $bytes=$utf8.GetBytes($wire)
    Send-Bytes $job $bytes
    [void](Complete-Call $job lost $bytes)
    $call=$log.calls.lost
    $call.role='meter'
    $call.closedReader=$true
    Remember-World lost $dir
    Confirm-Condition ($call.exit -eq 9 -and !$call.stdout -and (Test-Path "$dir\bill\000")) 'lost after effect'
}
function Affirm-Status($tag,$phase,$used,$n){
    Confirm-Condition ($log.calls[$tag].stdout.StartsWith("62 $phase $used $(8-$used) $n ")) "$tag phase"
}
function Resolve-Next($dir,$q,$y){
    Call-Lab "issue$q" live $dir "6`n"
    $wire=$log.calls["issue$q"].stdout
    Call-Lab "bill$q" meter $dir $wire 0 "71 $q $y`n"
    Call-Lab "stage$q" live $dir (Command-Key $wire 8)
    Affirm-Status "stage$q" 3 $q ($q+1)
    Call-Lab "commit$q" live $dir (Command-Key $wire 9)
    Confirm-Condition ($log.states["commit$q"]['w/00'+($q+2)] -ceq $base.slots['00'+($q+2)]) "step $q"
}
