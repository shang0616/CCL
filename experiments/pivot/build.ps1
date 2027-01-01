param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Pivot $Run
try{
    Start-Lab
    foreach($k in $roles){
        $dir="$out\$k"
        Copy-Input $seed $dir source
        $parts=@('pulse/events',"pivot/$k",'pivot/program','pivot/slice','pivot/dispatch','pivot/loop')
        $recipe=if($k -eq 'review'){'review.plan'}else{'live.plan'}
        Copy-Input pivot $dir $recipe recipe
        $seq=''
        for($i=0;$i -lt $parts.Count;$i++){
            Copy-Input $homeDir $dir "$($parts[$i]).cclng" ('add/{0:d3}' -f $i)
            $seq+="$($i+28)`n"
        }
        [IO.File]::WriteAllText("$dir\make.ints","1`n"+$seq)
        [IO.File]::WriteAllText("$dir\check.ints","0`n"+$seq)
        Run-Image "$k-make" $prep $dir ([IO.File]::ReadAllText("$dir\make.ints"))
        Run-Image "$k-check" $prep $dir ([IO.File]::ReadAllText("$dir\check.ints")) 0 $log.calls["$k-make"].stdout
        Run-Image "$k-build" $cc $dir
        $log.images[$k]=Get-Identity "$dir\linked.exe"
        $expected=@($apiNames|ForEach-Object{"KERNEL32.dll/$_"})+'bcrypt.dll/BCryptGenRandom'
        Confirm-Condition ((@(Read-Imports "$dir\linked.exe") -join ',') -ceq ($expected -join ',')) 'imports'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
