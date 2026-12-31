param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\history.ps1"
Open-FirstCut $Run
try{
    Use-FirstCut $Build
    $log.tapes=[ordered]@{}
    foreach($tag in 'past0','past1','past2','past3','past4','past5','past6','past7','link','mask','double'){
        $d="$out\$tag"
        Set-History $d $tag
        Remember-World "$tag-before" $d
        Run-Image $tag "$out\capture\linked.exe" $d "704`n11`n"
        Remember-World $tag $d
        $log.tapes[$tag]=[Convert]::ToHexString([IO.File]::ReadAllBytes("$d\gold"))
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
