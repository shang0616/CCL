param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
# Full-project control. Raw revised units, stock preparation and compiler.
# No Splice selection code and no owner delta participate.
Open-Splice $Run
try{
    $seed="$homeDir\target\splice\$Build\seed"
    $prep="$seed\prep\linked.exe"
    $cc="$seed\bin\ccl.exe"
    Confirm-Condition ((Get-Identity $cc) -ceq $base.station['ccl.exe'] -and (Get-Identity $prep) -ceq $base.loader) 'images'
    $trial=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $effects=Get-Content "$repo\v02\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($name in 'live','meter','newLive','newMeter'){
        $job=if($name.EndsWith('Meter') -or $name -eq 'meter'){2}else{1}
        $dir="$out\$name"
        Copy-Input $seed $dir source
        Copy-Input tally $dir offset.cclng add/000
        Copy-Input pulse $dir events.cclng add/001
        if($job -eq 1){
            Copy-Input tally $dir live.plan recipe
            Copy-Input pulse $dir loop.cclng add/002
            $index=3
            $ids=7,8,10,11,13,28,29,30,31
        }else{
            Copy-Input tally $dir meter.plan recipe
            Copy-Input tally $dir meter.cclng add/003
            $index=2
            $ids=7,8,11,28,29,30,31
        }
        $src=Source-Bytes 1
        $expected=$trial.products["$job"]
        if($name.StartsWith('new')){
            $src=$utf8.GetBytes($utf8.GetString($src).Replace('lines<32','lines<23'))
            $expected=$effects.products["$job"]
        }
        [IO.File]::WriteAllBytes("$dir\add\00$index",$src)
        $sel=($ids|ForEach-Object{"$_`n"}) -join ''
        Remember-World "$name-before" $dir
        Run-Image "$name-make" $prep $dir ("1`n"+$sel)
        Remember-World "$name-prepared" $dir
        Run-Image "$name-build" $cc $dir
        Remember-World $name $dir
        $actual=[IO.File]::ReadAllBytes("$dir\linked.exe")
        $log.images[$name]=Get-Digest $actual
        Confirm-Condition ([Convert]::ToBase64String($actual) -ceq $expected) "$name identity"
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
