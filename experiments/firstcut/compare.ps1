param([string]$Run,[string]$Build,[string]$Control)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\material.ps1"
Open-FirstCut $Run
try{
    Use-FirstCut $Build
    Read-Compiler $Build
    $r=Get-Content "$repo\$Control\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $r.ok 'gold'
    $log.pe=[ordered]@{}
    foreach($v in 0..9){
        $name="site$v"
        $d="$out\$name"
        Set-Project $d $v
        Stock-Image $name $d
        $prior=if($v -in 7,8){$r.pe.reader}else{$r.pe.meter}
        [IO.File]::WriteAllBytes("$d\gold",[Convert]::FromBase64String($prior))
        Invoke-Review build $name $d (0..4)
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
