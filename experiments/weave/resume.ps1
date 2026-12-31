param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\pipe.ps1"
Open-Weave $Run
try{
    Use-Weave $Build
    $last=Get-Content "$repo\v05\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $dir="$out\resume"
    foreach($k in 'loss','open','ask','bill','end','done','sample'){New-Folder "$dir\$k"}
    foreach($pair in $last.counter.GetEnumerator()){
        Confirm-Condition ($pair.Key -cmatch '^(permit|(ask|bill|end|done|open|sample|loss)/[0-9]{3})$') 'saved slot'
        [IO.File]::WriteAllBytes("$dir\$($pair.Key)",[Convert]::FromHexString($pair.Value))
    }
    Check-Set (Get-Inventory $dir) $last.states.counter 'exact failed snapshot'
    Call-Lab inspect agent $dir "0`n" 0 ($last.calls.counter.stdout.Replace('653 1 6 0 2 3 1 0','653 0 6 0 2 3 1 0'))
    Copy-Input $dir $dir bill/000 open/000
    Invoke-Relay first $dir '653 1 6 0 3 3 0 0'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
