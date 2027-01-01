param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
Open-Crosscheck $Run
try{
    $built=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $root="$homeDir\target\crosscheck"
    $seed="$root\$Build\seed"
    $dir="$out\archive"
    foreach($file in 'station.exe','source','prep/a','prep/plan'){Copy-Input $seed $dir $file}
    New-Folder "$dir\bin"
    Copy-Input crosscheck $dir 使用说明.txt
    foreach($kind in 'keep','decide'){
        $paths=@('recipe','add/000','add/001','make.ints')
        if($kind -eq 'keep'){$paths+='add/002'}
        foreach($p in $paths){
            Copy-Input "$root\$Build\$kind" "$dir\$kind" $p
        }
    }
    $cases=@(
        @('prefix','v02','tail-0','keep'),@('first','v04','wrong-0','decide'),
        @('archive','v04','wrong-3','decide'),@('extra','v02','tail-1','keep'),
        @('single','v04','wrong-4','decide'),@('reject','v04','veto-4','decide'),
        @('ambig','v04','sameor-4','decide'))
    foreach($row in $cases){
        $d="$dir\$($row[0])"
        $ref=Get-Content "$repo\$($row[1])\result.json" -Raw|ConvertFrom-Json -AsHashtable
        foreach($k in $ref.states[$row[2]].Keys){
            if($k -ne 'memo'){Copy-Input "$root\$($row[1])\$($row[2])" $d $k}
        }
        [IO.File]::WriteAllText("$d\query.ints",$ref.calls[$row[2]].stdin)
    }
    # The existing kit was assembled and checked before the first launch failed.
    $zip="$repo\v06\CCL-Crosscheck-1.zip"
    $original=Get-Content "$repo\v06\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition ($original.zip -ceq (Get-Identity $zip)) 'kit identity'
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
    foreach($kind in 'keep','decide'){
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
        if($kind -eq 'keep'){$from=$d}else{Copy-Input $from $d memo}
        $ref=Get-Content "$repo\$batch\result.json" -Raw|ConvertFrom-Json -AsHashtable
        Remember-World "$name-before" $d
        Run-Image "$name-demo" "$cold\$kind\linked.exe" $d ([IO.File]::ReadAllText("$d\query.ints")) 0 $ref.calls[$task].stdout
        Remember-World "$name-after" $d
        $expected=@{}+$log.states["$name-before"]
        if($kind -eq 'keep'){$expected.memo=Get-Digest ([Convert]::FromHexString($ref.memos[$task]))}
        Check-Set $expected $log.states["$name-after"] $name
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
