param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v01')
. "$PSScriptRoot\support.ps1"
Open-Pivot $Run
try{
    Get-Actors $Build
    $dir="$out\kit"
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\seed" $dir $p}
    New-Folder "$dir\bin"
    New-Input "$dir\demo" $tasks.switch
    foreach($k in 'pivot','review'){
        foreach($p in 'recipe','make.ints'){Copy-Input "$root\$k" "$dir\$k" $p}
        foreach($f in Get-ChildItem "$root\$k\add" -File){Copy-Input "$root\$k" "$dir\$k" "add/$($f.Name)"}
    }
    Copy-Input pivot $dir 使用说明.txt
    $live=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $parts=[ordered]@{first=(Get-Lines $tasks.switch 1 6);later=(Get-Lines $tasks.switch 7);original=(Get-Lines $tasks.switch)}
    foreach($k in $parts.Keys){[IO.File]::WriteAllText("$dir\$k",$parts[$k])}
    $zip="$ev\CCL-Pivot-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
    $cold="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$cold)
    Check-Set (Get-Inventory $cold) $log.files 'kit'
    Run-Image build "$cold\station.exe" $cold "1`n" 0 $sequence
    Run-Image verify "$cold\station.exe" $cold "0`n" 0 $sequence
    Check-Set (Get-Products "$cold\bin") $base.station 'station'
    $cc="$cold\bin\ccl.exe"
    Run-Image prep $cc "$cold\prep"
    $prep="$cold\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'prep'
    $original=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $log.rebuilt=[ordered]@{}
    foreach($k in 'pivot','review'){
        Copy-Input $cold "$cold\$k" source
        Run-Image "$k-make" $prep "$cold\$k" ([IO.File]::ReadAllText("$cold\$k\make.ints")) 0 $original.calls["$k-make"].stdout
        Run-Image "$k-build" $cc "$cold\$k"
        $log.rebuilt[$k]=Get-Identity "$cold\$k\linked.exe"
        Confirm-Condition ($log.rebuilt[$k] -ceq $log.images[$k]) 'cold actor'
    }
    $script:root=$cold
    $d="$cold\demo"
    foreach($k in 'first','later','original'){
        $role=if($k -eq 'original'){'review'}else{'pivot'}
        Run-Flow $k $role $d ([IO.File]::ReadAllText("$cold\$k"))
    }
    Check-Set $log.states.later $live.states['switch-pivot'] 'cold'
    Check-Set $log.states.original $log.states.later 'read only'
    Confirm-Condition ($log.calls.original.stdout -ceq "16 7`n") 'owner'
    $d="$out\custom"
    New-Input $d $tasks.switch
    $interactive="71 1 3 0 1 1`r`n71 2 1 0 1 1`r`n71 3 1 1 1 7`r`n71 4 1 3 1 2`r`n71 5 2 1 2 0`r`n"
    Run-Flow custom pivot $d $interactive
    Run-Flow checked review $d $interactive "5 7`n"
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
