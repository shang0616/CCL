param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\library.ps1"
Open-ProofPath $Run
try{
    Use-ProofPath $Build
    $prep="$seed\prep\linked.exe"
    $cc="$seed\bin\ccl.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader -and (Get-Identity $cc) -ceq $base.station['ccl.exe']) 'trusted products'
    Write-Project codec "$out\codec"
    Build-Codec "$out\codec"
    foreach($i in 1..3){
        $tag="block$i"
        $d="$out\$tag"
        Set-Block $d
        $wire=Request-Lines $i 7
        try{
            Call-Lab "$tag-layout" codec $d "0`n"
            Run-Series $tag $d $wire
            Call-Lab "$tag-encode" codec $d $wire
        }finally{Save-Slots $d "$tag-packed"}
        Confirm-Condition ($log.calls["$tag-encode"].stdout.EndsWith("664 6 394 379`n")) 'all sources withdrawn'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
