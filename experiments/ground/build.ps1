param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Ground $Run
try{
    Start-Lab
    foreach($k in $roles){
        $dir="$out\$k"
        Copy-Input $seed $dir source
        $parts=@('footprint/common','ground/common')
        if($k -eq 'match'){$parts=@('pairstep/choose','shutter/guard')}
        if($k -in 'intake','inspect'){$parts+='ground/verify'}
        $parts+="ground/$k"
        Copy-Input ground $dir "$k.plan" recipe
        $seq=''
        for($i=0;$i -lt $parts.Count;$i++){
            Copy-Input $homeDir $dir "$($parts[$i]).cclng" ('add/{0:d3}' -f $i)
            $seq+="$($i+28)`n"
        }
        [IO.File]::WriteAllText("$dir\make.ints","1`n"+$seq)
        [IO.File]::WriteAllText("$dir\check.ints","0`n"+$seq)
        Compile-FirstCut $k $dir
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
