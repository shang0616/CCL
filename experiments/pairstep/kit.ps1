param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-PairStep $Run
try{
    $root="$homeDir\target\pairstep"
    $dir="$out\kit"
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\b01\seed" $dir $p}
    New-Folder "$dir\bin"
    $stages=[ordered]@{check='b01';choose='b02'}
    foreach($k in $stages.Keys){
        $job="$root\$($stages[$k])\$k"
        foreach($p in 'recipe','make.ints'){Copy-Input $job "$dir\$k" $p}
        foreach($f in Get-ChildItem "$job\add" -File){Copy-Input $job "$dir\$k" "add/$($f.Name)"}
    }
    Copy-Input pairstep $dir 使用说明.txt
    $pre=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $fb=Get-Content "$repo\v03\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $examples='equal','mirror','forget','short','adapter'
    foreach($key in $examples){
        foreach($p in 'shell','program','image'){Copy-Input "$root\v01\$key" "$dir\$key" $p}
        Check-Set (Get-Inventory "$dir\$key") $pre.states[$key] 'old pair'
        [IO.File]::WriteAllText("$dir\$key\query",$pre.calls[$key].stdin)
    }
    foreach($f in $fb.states.normal.Keys){Copy-Input "$root\v03\normal" "$dir\lab" $f}
    $examples2=[ordered]@{ask='normal';public='swap';audit='swap-audit';outside='observer'}
    foreach($key in $examples2.Keys){
        [IO.File]::WriteAllText("$dir\lab\$key",$fb.calls[$examples2[$key]].stdin)
    }
    $zip="$ev\CCL-PairStep-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
    $cold="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$cold)
    Check-Set (Get-Inventory $cold) $log.files 'cold'
    Run-Image build "$cold\station.exe" $cold "1`n" 0 $sequence
    Run-Image verify "$cold\station.exe" $cold "0`n" 0 $sequence
    Check-Set (Get-Products "$cold\bin") $base.station 'station'
    $cc="$cold\bin\ccl.exe"
    Run-Image prep $cc "$cold\prep"
    $prep="$cold\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'prep identity'
    foreach($k in $stages.Keys){
        $r=Get-Content "$repo\$($stages[$k])\result.json" -Raw|ConvertFrom-Json -AsHashtable
        Copy-Input $cold "$cold\$k" source
        Run-Image "$k-make" $prep "$cold\$k" ([IO.File]::ReadAllText("$cold\$k\make.ints")) 0 $r.calls["$k-make"].stdout
        Run-Image "$k-build" $cc "$cold\$k"
        $log.images[$k]=Get-Identity "$cold\$k\linked.exe"
        Confirm-Condition ($log.images[$k] -ceq $r.images[$k]) 'cold build'
    }
    foreach($key in $examples){
        Run-Image $key "$cold\check\linked.exe" "$cold\$key" ([IO.File]::ReadAllText("$cold\$key\query")) 0 $pre.calls[$key].stdout
    }
    foreach($key in $examples2.Keys){
        Run-Image $key "$cold\choose\linked.exe" "$cold\lab" ([IO.File]::ReadAllText("$cold\lab\$key")) 0 $fb.calls[$examples2[$key]].stdout
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
