param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
Open-Footprint $Run
try{
    $built=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $root="$homeDir\target\footprint"
    $seed="$root\$Build\seed"
    $dir="$out\archive"
    foreach($file in 'station.exe','source','prep/a','prep/plan'){Copy-Input $seed $dir $file}
    New-Folder "$dir\bin"
    Copy-Input footprint $dir 使用说明.txt
    foreach($kind in 'capture','review'){
        foreach($p in 'recipe','add/000','add/001','make.ints'){
            Copy-Input "$root\$Build\$kind" "$dir\$kind" $p
        }
    }
    $cases=@(
        @('capture','v01','tail-2','capture'),@('review','v03','tail','review'),
        @('reroute/before','v01','jump-2','capture'),@('reroute/after','v02','jump-2','review'))
    foreach($row in $cases){
        $d="$dir\$($row[0])"
        $prior=Get-Content "$repo\$($row[1])\result.json" -Raw|ConvertFrom-Json -AsHashtable
        foreach($k in $prior.states["$($row[2])-in"].Keys){
            if($k -ne 'record'){Copy-Input "$root\$($row[1])\$($row[2])" $d $k}
        }
        [IO.File]::WriteAllText("$d\query.ints",$prior.calls[$row[2]].stdin)
    }
    $zip="$ev\CCL-Footprint-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
    $cold="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$cold)
    Check-Set (Get-Inventory $cold) $log.files 'archive'
    Run-Image build "$cold\station.exe" $cold "1`n" 0 $sequence
    Run-Image verify "$cold\station.exe" $cold "0`n" 0 $sequence
    Check-Set (Get-Products "$cold\bin") $base.station 'generation'
    $cc="$cold\bin\ccl.exe"
    Run-Image prep $cc "$cold\prep"
    $prep="$cold\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'loader'
    foreach($kind in 'capture','review'){
        $d="$cold\$kind"
        Copy-Input $cold $d source
        Run-Image "$kind-make" $prep $d ([IO.File]::ReadAllText("$d\make.ints")) 0 $built.calls["$kind-make"].stdout
        Run-Image "$kind-build" $cc $d
        $log.images[$kind]=Get-Identity "$d\linked.exe"
        Confirm-Condition ($log.images[$kind] -ceq $built.images[$kind]) 'cold image'
    }
    foreach($row in $cases){
        $name,$batch,$task,$kind=$row
        $d="$cold\$name"
        if($kind -eq 'capture'){$from=$d}else{Copy-Input $from $d record}
        $prior=Get-Content "$repo\$batch\result.json" -Raw|ConvertFrom-Json -AsHashtable
        Remember-World "$name-before" $d
        Run-Image "$name-demo" "$cold\$kind\linked.exe" $d ([IO.File]::ReadAllText("$d\query.ints")) 0 $prior.calls[$task].stdout
        Remember-World "$name-after" $d
        $expected=@{}+$log.states["$name-before"]
        if($kind -eq 'capture'){$expected.record=$prior.states["$task-out"].record}
        Check-Set $expected $log.states["$name-after"] $name
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
