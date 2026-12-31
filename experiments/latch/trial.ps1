param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
Open-Latch $Run
try{
    Use-Stage $Build
    foreach($id in 1,2,3){
        $dir="$out\candidate$id"
        Set-Case $dir $id
        if($id -lt 3){
            Set-Repair $dir
            Repair-Source $dir "restore$id"
        }else{Copy-Input latch $dir main.cclng add/003}
        Invoke-Decision $dir "inspect$id" 0 0 $id
        Invoke-Decision $dir "issue$id" 1 11 $id
        Invoke-Decision $dir "verify$id" 3 12 $id
        Invoke-Decision $dir "again$id" 1 10 $id
        $direct="$out\direct$id"
        Set-Case $direct $id
        Invoke-Decision $direct "direct$id" 2 11 $id
        $hash=Save-Product "product$id" $dir
        $reference=@($target.images.live,$target.images.meter,$log.images.issue)[$id-1]
        Confirm-Condition ($hash -ceq $reference -and (Get-Identity "$direct\built") -ceq $hash) 'product bytes'
        $log["ref$id"]=[Convert]::ToBase64String([IO.File]::ReadAllBytes("$dir\archive"))
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
