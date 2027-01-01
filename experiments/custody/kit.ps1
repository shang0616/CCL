param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Custody $Run
try{
    $root="$homeDir\target\custody"
    $dir="$out\kit"
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\b02\seed" $dir $p}
    New-Folder "$dir\bin"
    foreach($p in 'add/000','add/001','add/002','add/003','recipe','make.ints'){Copy-Input "$root\b02\gate" "$dir\gate" $p}
    Copy-Input custody $dir 使用说明.txt
    $sample=[ordered]@{
        derived=@('v01','digits-1-eval')
        ready=@('v03','digits-1-plan')
        blocked=@('v04','held')
        checked=@('v03','digits-1-end')
        wrong=@('v01','old-shared')
        coherent=@('v04','coherent')
    }
    $expect=@{}
    foreach($key in $sample.Keys){
        $stage,$tag=$sample[$key]
        $r=Get-Content "$repo\$stage\result.json" -Raw|ConvertFrom-Json -AsHashtable
        $d="$dir\$key"
        New-Folder "$d\start"
        New-Folder "$d\done"
        foreach($f in $r.states[$tag].Keys){
            Copy-Input "$root\$stage\$(if($tag.StartsWith('digits-1-')){'digits-1'}else{$tag})" $d $f
        }
        Check-Set (Get-Inventory $d) $r.states[$tag] 'record'
        [IO.File]::WriteAllText("$d\read.ints",$r.calls[$tag].stdin)
        $expect[$key]=$r.calls[$tag].stdout
    }
    $zip="$ev\CCL-Custody-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
    $cold="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$cold)
    Check-Set (Get-Inventory $cold) $log.files 'kit'
    Run-Image build "$cold\station.exe" $cold "1`n" 0 $sequence
    Run-Image verify "$cold\station.exe" $cold "0`n" 0 $sequence
    Check-Set (Get-Products "$cold\bin") $base.station 'products'
    $cc="$cold\bin\ccl.exe"
    Run-Image prep $cc "$cold\prep"
    $prep="$cold\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'loader'
    $b=Get-Content "$repo\b02\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Copy-Input $cold "$cold\gate" source
    Run-Image gate-make $prep "$cold\gate" ([IO.File]::ReadAllText("$cold\gate\make.ints")) 0 $b.calls['gate-make'].stdout
    Run-Image gate-build $cc "$cold\gate"
    $actor="$cold\gate\linked.exe"
    $log.images.gate=Get-Identity $actor
    Confirm-Condition ($log.images.gate -ceq $b.images.gate) 'cold identity'
    foreach($key in $sample.Keys){
        $d="$cold\$key"
        $log.states[$key]=Get-Inventory $d
        Run-Image $key $actor $d ([IO.File]::ReadAllText("$d\read.ints")) 0 $expect[$key]
        Check-Set (Get-Inventory $d) $log.states[$key] 'read only'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
