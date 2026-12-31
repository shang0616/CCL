param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
# Work only on isolated copies. A valid checksum alone must not convince the judge.
function Fork-View($from,$name){
    $dest="$out\$name"
    New-View $dest
    foreach($file in (Get-Inventory $from).Keys){Copy-Input $from $dest $file}
    return $dest
}
function Change-Draft($dir,$epoch,$edits){
    $slot='{0:d3}' -f $epoch
    $offset=[int]((Get-Item "$dir\obs\$slot").Length / 4)
    $file="$dir\draft\$slot"
    $bytes=[IO.File]::ReadAllBytes($file)
    foreach($edit in $edits.GetEnumerator()){
        [BitConverter]::GetBytes([int]($edit.Value+1)).CopyTo($bytes,4*($offset+$edit.Key))
    }
    [long]$sum=0
    for($j=0;$j -lt $bytes.Length-4;$j+=4){
        $sum=(257*$sum+[BitConverter]::ToUInt32($bytes,$j)+1)%1000000007
    }
    [BitConverter]::GetBytes([int]($sum+1)).CopyTo($bytes,$bytes.Length-4)
    [IO.File]::WriteAllBytes($file,$bytes)
}
function Reject($dir,$label,$request,$role='judge'){
    Remember-World "$label-start" $dir
    try{Call-Lab $label $role $dir $request 2 ''}finally{Save-Slots $dir $label}
    Check-Set $log.states["$label-start"] $log.states[$label] $label
}
Open-ProofPath $Run
try{
    Use-ProofPath $Build
    $a="$out\trial"
    New-View $a
    Epoch $a 0 1 0
    Epoch $a 1 0 1
    Epoch $a 2 1 0 "$g 0 5 1 7"
    Epoch $a 3 0 255
    Epoch $a 4 1 0 ($g.Replace('4 10 6','4 4 6'))
    $wire=Request-Lines 3 5
    Call-Lab captured meter $a $wire 0 $wire
    Check-Limit
    $job=New-Native "$out\agent\linked.exe" $a
    $payload=$utf8.GetBytes($wire)
    try{
        $job.p.StandardInput.BaseStream.Write($payload)
        $job.p.StandardInput.BaseStream.Flush()
        while(!$job.p.HasExited -and $job.timer.ElapsedMilliseconds -lt 3000 -and $job.data.Length -lt $payload.Length){
            [Threading.Thread]::Sleep(2)
        }
        $alive=!$job.p.HasExited
    }finally{
        if(!$job.p.HasExited){$job.p.Kill()}
        [void](Complete-Call $job stopped $payload)
        $log.calls.stopped.alive=$alive
        Save-Slots $a beforeCheck
    }
    Confirm-Condition ($alive -and $log.calls.stopped.exit -ne 0 -and $log.calls.stopped.stdout -ceq $wire) 'kill before review'
    $r=Fork-View $a removed
    Change-Draft $r 1 @{15=0;16=1}
    Reject $r removed "1 3`n"
    $r=Fork-View $a stale
    [IO.File]::Copy("$r\draft\000","$r\draft\001",$true)
    Reject $r stale "1 3`n"
    $r=Fork-View $a shortcut
    # The old route is still possible but is no longer optimal.
    Change-Draft $r 2 @{10=2;11=2;12=5;13=5;14=5;8=2}
    # Match the changed length as well as the outer checksum.
    $file="$r\draft\002"
    $bytes=[IO.File]::ReadAllBytes($file)
    [IO.File]::WriteAllBytes($file,($bytes+[byte[]]@(0,0,0,0)))
    Change-Draft $r 2 @{15=0;16=1}
    Reject $r shortcut "2 3`n"
    $r=Fork-View $a lower
    Change-Draft $r 4 @{13=5}
    Reject $r lower "4 3`n"
    $r=Fork-View $a missing
    Change-Draft $r 3 @{14=5}
    Reject $r missing "3 3`n"
    $r=Fork-View $a permission
    $file="$r\permit\001"
    [IO.File]::WriteAllText($file,[IO.File]::ReadAllText($file).Replace("1 1 1 1`n","1 1 0 1`n"))
    Reject $r permission "1 3`n"
    $r=Fork-View $a changed
    Reject $r changed "1 1`n" meter
    $r=Fork-View $a damage
    [IO.File]::WriteAllBytes("$r\obs\000",[byte[]]@(1,2,3,4))
    Reject $r damage "1 3`n" agent
    Run-Series resumed $a $wire
    foreach($k in $log.beforeCheck.Keys){
        Confirm-Condition ($log.resumed[$k] -ceq $log.beforeCheck[$k]) 'resume did not replace material'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
