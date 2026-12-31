# External evidence, bound to an already recorded fact. Quiescent append only.
function Add-Loss($dir,$slot,[int]$kind,[int]$other){
    $body=[IO.File]::ReadAllBytes("$dir\done\$slot")
    [byte[]]$payload=$body+[BitConverter]::GetBytes([int]($kind+1))+[BitConverter]::GetBytes([int]($other+1))
    [long]$digest=0
    for($i=0;$i -lt $payload.Length;$i+=4){
        $digest=(257*$digest+[BitConverter]::ToUInt32($payload,$i)+1)%1000000007
    }
    Confirm-Condition (!(Test-Path "$dir\loss\$slot")) 'new external evidence'
    [IO.File]::WriteAllBytes("$dir\loss\$slot",($payload+[BitConverter]::GetBytes([int]($digest+1))))
}
function Check-Replay($tag,$dir,$result){
    Remember-World "before-$tag" $dir
    try{Call-Lab $tag agent $dir "1`n"}finally{Save-Slots $dir $tag}
    Confirm-Condition ($log.calls[$tag].stdout.EndsWith("$result`n")) "$tag outcome"
    Check-Set $log.states["before-$tag"] $log.states[$tag] 'no evidence destroyed or new writes'
}
