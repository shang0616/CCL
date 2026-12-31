param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
# A separate owner describes the whole replacement line, not the producer's byte range.
function Author-Line($line,$replacement){
    $pos=$text.IndexOf($line,[StringComparison]::Ordinal)
    Confirm-Condition ($pos -ge 0 -and $pos -eq $text.LastIndexOf($line,[StringComparison]::Ordinal)) 'unique'
    $bytes=$utf8.GetBytes($replacement)
    $ms=[IO.MemoryStream]::new()
    try{
        $ms.Write([byte[]]@(83,68,49,2,3,31,1))
        foreach($n in $pos,$line.Length,$bytes.Length){$ms.Write([BitConverter]::GetBytes([int]$n),0,3)}
        $ms.Write($bytes)
        return ,$ms.ToArray()
    }finally{$ms.Dispose()}
}
function Set-Next($dir,$job,$delta){
    Set-Inputs $dir $job $src
    $route=Get-Route $job
    $route[4]=2;$route[5]=3
    [IO.File]::WriteAllBytes("$dir\order",$route)
    [IO.File]::WriteAllBytes("$dir\delta",$delta)
}
Open-Splice $Run
try{
    Use-Stage $Build
    $log.deltas=[ordered]@{}
    $log.products=[ordered]@{}
    $src=Source-Bytes 1
    $text=$utf8.GetString($src)
    $line="        require(lines<32)`n"
    $replace="        require(lines<23)`n"
    $auth=Author-Line $line $replace
    $log.limit=[Convert]::ToBase64String($auth)
    $delta=Make-Delta limitEdit $src ($utf8.GetBytes($text.Replace($line,$replace))) 31 2
    foreach($job in 1,2){
        $d="$out\branch$job"
        Set-Next $d $job $delta
        Step-Job $d "see$job" $job 0 0 -parentRev 2
        Step-Job $d "unknown$job" $job 1 5 -parentRev 2
        Step-Job $d "projection$job" $job 2 $(if($job -eq 1){7}else{11}) -parentRev 2
        Step-Job $d "noProof$job" $job 4 5 -parentRev 2
        [IO.File]::WriteAllBytes("$d\proof",$auth)
        Step-Job $d "approved$job" $job 1 $(if($job -eq 1){11}else{10}) -parentRev 2
        Step-Job $d "verified$job" $job 4 12 -parentRev 2
        $log.products["$job"]=[Convert]::ToBase64String([IO.File]::ReadAllBytes("$d\built"))
    }
    Confirm-Condition ((Get-Identity "$out\branch1\built") -cne $target.images.live -and (Get-Identity "$out\branch2\built") -ceq $target.images.meter) 'differential effect'
    $d="$out\comment"
    $line=$text.Substring(0,$text.IndexOf("`n")+1)
    $replace=$line.Replace('Tally','TALLY')
    $auth=Author-Line $line $replace
    $log.commentProof=[Convert]::ToBase64String($auth)
    $delta=Make-Delta commentEdit $src ($utf8.GetBytes($text.Replace($line,$replace))) 31 2
    Set-Next $d 2 $delta
    Step-Job $d commentLimited 2 2 7 -parentRev 2
    [IO.File]::WriteAllBytes("$d\proof",$auth)
    Step-Job $d commentExact 2 1 11 -parentRev 2
    Confirm-Condition ((Get-Identity "$d\built") -ceq $target.images.meter) 'comment PE'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
