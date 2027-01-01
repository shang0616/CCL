# Trusted single writer. It understands only numeric slot requests and
# exclusive claims. No access to the candidate's schedule format or answers.
param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
function Add-Once([string]$path,[byte[]]$data){
    $stream=[IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try{$stream.Write($data,0,$data.Length);$stream.Flush($true)}finally{$stream.Dispose()}
}
function Read-Dispatch($tag,$dir,$epoch){
    Invoke-Gate $tag $dir $epoch
    $wire=$log.calls[$tag].stdout
    Confirm-Condition ($wire -cmatch '\A761\n([0-9]{1,2}\n){2,25}\z') 'no actionable list'
    $words=[int[]]$wire.TrimEnd().Split("`n")
    $ids=$words[2..($words.Length-1)]
    Confirm-Condition ($words[1] -eq $ids.Count -and $ids.Count -le 24 -and
        ($ids|Measure-Object -Maximum).Maximum -lt 24 -and @($ids|Sort-Object -Unique).Count -eq $ids.Count) 'outside fixed slots'
    return $ids
}
function Submit-Job($family,$key,$dir,$epoch,$id,[switch]$Hold){
    $slot='{0:d3}' -f [int]$id
    $tag="$key-$slot"
    $job="$out\run\$tag"
    $allowed="$out\owner\$family\binary\item"
    $ticket=[byte[]]($epoch,$id)
    Check-Limit
    Add-Once "$dir\start\$slot" $ticket
    Copy-Input $allowed $job $slot linked.exe
    Confirm-Condition ((Get-Identity "$job\linked.exe") -ceq (Get-Identity "$allowed\$slot")) 'owner image'
    $raw=Invoke-Native "$job\linked.exe" $job $tag @() text @(0)
    $entry=[byte[]]($ticket+[byte]$log.calls[$tag].exit+$raw)
    if($Hold){Add-Once "$out\held" $entry}else{Add-Once "$dir\done\$slot" $entry}
}
Open-Custody $Run
try{
    Connect-Custody b02
    Open-Materials
    $epoch=30
    foreach($family in 'digits','sum'){
        foreach($mode in 0,1){
            $epoch++
            $key="$family-$mode"
            $d="$out\$key"
            New-Scope $d $family $mode $epoch
            $pending=@(Read-Dispatch "$key-plan" $d $epoch)
            if($key -eq 'digits-1'){
                # Stop delivery after the second launch. Restart the CCL process
                # at each observation. Do not invent a new execution after a gap.
                Submit-Job $family $key $d $epoch $pending[0]
                $pending=@(Read-Dispatch partial $d $epoch)
                $id=$pending[0]
                Submit-Job $family $key $d $epoch $id -Hold
                Invoke-Gate blocked $d $epoch
                Confirm-Condition ($log.calls.blocked.stdout -ceq "764`n8`n$id`n") 'no retry'
                $slot='{0:d3}' -f $id
                $locked=$false
                try{Add-Once "$d\start\$slot" ([byte[]]($epoch,$id))}catch [IO.IOException]{$locked=$true}
                Confirm-Condition $locked 'double reservation'
                $log.duplicateRejected=$locked
                Add-Once "$d\done\$slot" ([IO.File]::ReadAllBytes("$out\held"))
                $pending=@(Read-Dispatch resumed $d $epoch)
            }
            foreach($id in $pending){Submit-Job $family $key $d $epoch $id}
            Invoke-Gate "$key-end" $d $epoch
            Confirm-Condition ($log.calls["$key-end"].stdout.StartsWith("762`n")) 'no final verdict'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
