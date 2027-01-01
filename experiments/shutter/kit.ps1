param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Shutter $Run
try{
    Connect-Shutter b01
    $dir="$out\kit"
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\seed" $dir $p}
    New-Folder "$dir\bin"
    foreach($k in 'guard','choose'){
        foreach($p in 'recipe','make.ints'){Copy-Input "$root\$k" "$dir\$k" $p}
        foreach($f in Get-ChildItem "$root\$k\add" -File){Copy-Input "$root\$k" "$dir\$k" "add/$($f.Name)"}
    }
    Copy-Input shutter $dir 使用说明.txt
    $v=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($name in 'roots','limited'){
        foreach($p in $v.states[$name].Keys){Copy-Input "$homeDir\target\shutter\v01\$name" "$dir\$name" $p}
        Check-Set (Get-Inventory "$dir\$name") $v.states[$name] 'tape'
        [IO.File]::WriteAllText("$dir\$name\begin","790`n")
    }
    $zip="$ev\CCL-Shutter-1.zip"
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
    $build=Get-Content "$repo\b01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($k in 'guard','choose'){
        Copy-Input $cold "$cold\$k" source
        Run-Image "$k-make" $prep "$cold\$k" ([IO.File]::ReadAllText("$cold\$k\make.ints")) 0 $build.calls["$k-make"].stdout
        Run-Image "$k-build" $cc "$cold\$k"
        Confirm-Condition ((Get-Identity "$cold\$k\linked.exe") -ceq $log.images[$k]) 'cold actor'
    }
    $script:root=$cold
    foreach($name in 'roots','limited'){
        Send-Chain $name "$cold\$name"
        foreach($i in 0..3){
            Confirm-Condition ($log.calls["$name-$i"].stdout -ceq $v.calls["$name-$i"].stdout) 'cold transcript'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
