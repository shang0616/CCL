param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Shutter $Run
try{
    Start-Lab
    Confirm-Condition ((Get-Identity $parentKit) -ceq $kitEntry.zip) 'prior kit'
    [IO.Compression.ZipFile]::ExtractToDirectory($parentKit,"$out\parent")
    Check-Set (Get-Inventory "$out\parent") $kitEntry.files 'parent'
    foreach($k in 'guard','choose'){
        $dir="$out\$k"
        Copy-Input $seed $dir source
        foreach($p in 'add/000','add/001'){Copy-Input "$out\parent\choose" $dir $p}
        $seq="28`n29`n"
        if($k -eq 'guard'){
            Copy-Input shutter $dir guard.cclng add/002
            Copy-Input shutter $dir guard.plan recipe
            $seq+="30`n"
        }else{Copy-Input "$out\parent\choose" $dir recipe}
        [IO.File]::WriteAllText("$dir\make.ints","1`n"+$seq)
        [IO.File]::WriteAllText("$dir\check.ints","0`n"+$seq)
        Compile-FirstCut $k $dir
    }
    Confirm-Condition ($log.images.choose -ceq $parentRun.images.choose) 'same chooser'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
