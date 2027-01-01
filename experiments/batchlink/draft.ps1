param([Parameter(Mandatory)][string]$Run,[string]$Build='b01')
. "$PSScriptRoot\support.ps1"
Open-BatchLink $Run
try{
    Connect-Actors $Build
    $epoch=30
    foreach($name in 'digits','sum'){
        foreach($mode in 0,1){
            $key="$name-$mode"
            $d="$out\$key"
            New-Folder $d
            $epoch++
            $p=[byte[]](@(75,1,$epoch,$mode,1)+[IO.File]::ReadAllBytes("$homeDir\rebind\$name.cclng"))
            [IO.File]::WriteAllBytes("$d\order",$p)
            Invoke-Actor draft $key $d $epoch
            Confirm-Condition ($log.calls[$key].stdout.StartsWith("752`n")) 'publish'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
