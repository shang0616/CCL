param([Parameter(Mandatory)][string]$Run,[string]$Build='b02',[string]$From='v06')
. "$PSScriptRoot\support.ps1"
Open-Ground $Run
try{
    Get-Actors $Build
    $dir="$out\kit"
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\seed" $dir $p}
    New-Folder "$dir\bin"
    New-WorldDir "$dir\demo"
    New-Folder "$dir\case"
    foreach($k in $roles[1..3]){
        foreach($p in 'recipe','make.ints'){Copy-Input "$root\$k" "$dir\$k" $p}
        foreach($f in Get-ChildItem "$root\$k\add" -File){Copy-Input "$root\$k" "$dir\$k" "add/$($f.Name)"}
    }
    Copy-Input ground $dir 使用说明.txt
    $live=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($i in 0..6){
        [IO.File]::WriteAllText("$dir\case\$i.ints",$live.calls["evidence-$i-intake"].stdin)
    }
    $zip="$ev\CCL-Ground-1.zip"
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
    foreach($k in $roles[1..3]){
        Copy-Input $cold "$cold\$k" source
        Run-Image "$k-make" $prep "$cold\$k" ([IO.File]::ReadAllText("$cold\$k\make.ints")) 0 $original.calls["$k-make"].stdout
        Run-Image "$k-build" $cc "$cold\$k"
        $log.rebuilt[$k]=Get-Identity "$cold\$k\linked.exe"
        Confirm-Condition ($log.rebuilt[$k] -ceq $log.images[$k]) 'cold actor'
    }
    $script:root=$cold
    foreach($i in 0..6){
        Invoke-Flow "$cold\demo" "cold-$i" ([IO.File]::ReadAllText("$cold\case\$i.ints"))
        Check-Set $log.states["cold-$i"] $live.states["evidence-$i"] 'cold store'
        foreach($k in $roles[1..3]){
            Confirm-Condition ($log.calls["cold-$i-$k"].stdout -ceq $live.calls["evidence-$i-$k"].stdout) 'cold wire'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
