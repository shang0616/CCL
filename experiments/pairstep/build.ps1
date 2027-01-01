param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-PairStep $Run
try{
    Start-Lab
    $dir="$out\check"
    Copy-Input $seed $dir source
    foreach($k in 'arith','product','check'){
        $id=@('arith','product','check').IndexOf($k)
        Copy-Input pairstep $dir "$k.cclng" ('add/{0:d3}' -f $id)
    }
    Copy-Input pairstep $dir check.plan recipe
    $ids="0`n0`n1`n28`n29`n30`n"
    [IO.File]::WriteAllText("$dir\make.ints","1`n"+$ids)
    [IO.File]::WriteAllText("$dir\check.ints","0`n"+$ids)
    Compile-FirstCut check $dir

    $common=[IO.File]::ReadAllText("$homeDir\footprint\common.cclng")
    $stream=[IO.File]::ReadAllText("$homeDir\pairstep\stream.cclng")
    $shell="fn step(x: I64, y: I64) -> I64:`n    return ?`n"+$common.Substring($common.IndexOf('fn unite('),$common.IndexOf('fn bit(')-$common.IndexOf('fn unite('))+$stream
    [IO.File]::WriteAllText("$out\shell",$shell)
    $rules=Get-Content experiments/pairstep/rules.json -Raw|ConvertFrom-Json -AsHashtable
    $rules.observer=$rules.roots
    foreach($k in $rules.Keys){
        $source=$shell.Replace('?', $rules[$k])
        if($k -eq 'observer'){$source=$source.Replace('print(unite(x%4,x/4))','print(unite(x%4,x%4))')}
        $job="$out\$k"
        New-Folder $job
        [IO.File]::WriteAllText("$job\a",$source)
        [IO.File]::WriteAllText("$job\plan","0 1`n")
        Run-Image "$k-build" $cc $job
        $log.images[$k]=Get-Identity "$job\linked.exe"
        Confirm-Condition ((@(Read-Imports "$job\linked.exe") -join ',') -ceq (($apiNames[0..4]|ForEach-Object{"KERNEL32.dll/$_"}) -join ',')) 'integer streams only'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
