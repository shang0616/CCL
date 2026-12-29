param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\common.ps1"
$archive="$homeDir\docs\evidence\root\b01\CCL-Root-1.zip"
$record=Get-Content docs/evidence/root/b01/result.json -Raw|ConvertFrom-Json -AsHashtable
function Expand-Source($name){
    $dir="$out\$name"
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,$dir)
    $inventory=Get-Inventory $dir
    Confirm-Condition ($inventory.Count -eq $record.sources.Count) 'extra file'
    foreach($entry in $record.sources.Keys){Confirm-Condition ($inventory[$entry] -ceq $record.sources[$entry]) $entry}
    return $dir
}
function Edit-Fixture($path,$old,$new){
    $s=[IO.File]::ReadAllText($path,$utf8)
    Confirm-Condition ($s.IndexOf($old) -ge 0 -and $s.IndexOf($old) -eq $s.LastIndexOf($old)) 'ambiguous fixture'
    [IO.File]::WriteAllText($path,$s.Replace($old,$new),$utf8)
}
function Inspect-Recipe($dir,$label){
    Invoke-Step $dir "$label-base" base.exe
    $log.slots[$label]=Read-Slots "$dir\lift.exe" $true
    Confirm-Condition ((Get-Identity "$dir\mirror.exe") -ceq $record.initial.sha) 'first generation'
    Invoke-Step $dir "$label-lift" lift.exe
    $log.builder[$label]=Test-Image "$dir\start.exe" $true
    if($label -in 'changed','late'){
        Confirm-Condition ($log.builder[$label].sha -cne $baseline.sources['start.exe']) 'expected revised builder'
    }else{
        Confirm-Condition ($log.builder[$label].sha -ceq $baseline.sources['start.exe']) 'unexpected builder'
    }
}
function Change-Order($dir){
    Edit-Fixture "$dir\suite\build.cclng" "    for id in 21..32:`n        compile(id)" "    compile(21)`n    for i in 0..10:`n        compile(31-i)"
}
Open-Root $Run 28
try{
    $log.archive=Get-Identity $archive
    Confirm-Condition ($record.ok -and $log.archive -ceq $record.archive) 'source identity'
    $log.slots=[ordered]@{};$log.builder=[ordered]@{}
    $ready=Expand-Source ready
    $log.initial=Get-Inventory $ready
    Inspect-Recipe $ready first
    Invoke-Step $ready generate start.exe
    Invoke-Step $ready validate build.exe
    $log.first=Test-Tools $ready
    $log.complete=Get-Inventory $ready
    $next="$out\second"
    foreach($name in $record.sources.Keys){
        if($name -cne 'base.exe'){Copy-Input $ready $next $name}
    }
    Copy-Input $ready $next mirror.exe base.exe
    $log.mirror=Get-Inventory $next
    Inspect-Recipe $next second
    Invoke-Step $next regenerate start.exe
    $log.second=Get-Inventory $next
    foreach($file in $log.complete.Keys){Confirm-Condition ($log.complete[$file] -ceq $log.second[$file]) "second $file"}

    # No application code changes except for the manually reordered final loop.
    $other=Expand-Source changed
    Change-Order $other
    Copy-Input $other $ev 'suite\build.cclng' 'changed.cclng'
    Inspect-Recipe $other changed
    Invoke-Step $other revised start.exe
    Invoke-Step $other recheck build.exe
    $log.changed=Test-Tools $other
    $log.alternate=Get-Inventory $other
    foreach($file in $log.complete.Keys){
        $different=$file -in 'suite/build.cclng','build.exe','start.exe'
        Confirm-Condition (($log.complete[$file] -cne $log.alternate[$file]) -eq $different) "revision $file"
    }
    # Consequences of the ordering are observable when the profile is invalid.
    $log.stopped=[ordered]@{}
    foreach($label in 'early','late'){
        $dir=Expand-Source $label
        if($label -eq 'late'){Change-Order $dir}
        [IO.File]::WriteAllText("$dir\suite\profile.cclng","fn main():`n    broken()`n",$utf8)
        Inspect-Recipe $dir $label
        Invoke-Step $dir "$label-stop" start.exe @(2)
        $log.stopped[$label]=Get-Inventory $dir
        foreach($i in 21..31){
            $f=$files[$i]
            $required=if($label -eq 'late'){$i -in 21,31}else{$i -lt 30}
            Confirm-Condition ($required -eq (Test-Path -LiteralPath "$dir\$f")) "$label unexpected side effect $f"
        }
    }
    $log.negative=[ordered]@{}
    foreach($label in 'different','occupied','read','print'){
        $dir=Expand-Source $label
        if($label -eq 'different'){Edit-Fixture "$dir\root\base.cclng" 'let entry = 230192366' 'let entry = 230192367'}
        if($label -eq 'occupied'){[IO.File]::WriteAllBytes("$dir\mirror.exe",([byte[]]::new($record.initial.size)))}
        if($label -eq 'read'){Edit-Fixture "$dir\root\lift.cclng" 'fn main():' "fn main():`n    let unused = read_ints()"}
        if($label -eq 'print'){Edit-Fixture "$dir\root\lift.cclng" 'fn main():' "fn main():`n    if false:`n        print(1)"}
        $before=Get-Inventory $dir
        Invoke-Step $dir $label base.exe @(2)
        $after=Get-Inventory $dir
        $log.negative[$label]=[ordered]@{before=$before;after=$after}
        foreach($f in $before.Keys){Confirm-Condition ($before[$f] -ceq $after[$f]) "$label changed $f"}
        if($label -in 'read','print'){
            Confirm-Condition ($after.Count -eq $before.Count+1 -and $after['mirror.exe'] -ceq $record.initial.sha) 'unexpected lifting'
        }else{Confirm-Condition ($after.Count -eq $before.Count) 'unexpected mirror'}
    }
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
