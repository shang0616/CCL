param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
. "$PSScriptRoot\trails.ps1"
Open-Triage $Run
try{
    $built=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $seed="$homeDir\target\triage\$Build\seed"
    $dir="$out\archive"
    foreach($file in 'station.exe','source','prep/a','prep/plan'){Copy-Input $seed $dir $file}
    New-Folder "$dir\bin"
    Copy-Input triage $dir 使用说明.txt
    foreach($kind in 'build','trail'){
        foreach($p in 'recipe','add/000','add/001','make.ints'){
            Copy-Input "$homeDir\target\triage\$Build\$kind" "$dir\$kind" $p
        }
        [IO.File]::WriteAllText("$dir\$kind\query.ints","690`n9`n3`n2`n")
    }
    Read-Materials
    Read-Gold v02
    Set-World "$dir\build" 12
    Set-Trail "$dir\trail" 6
    $zip="$ev\CCL-Triage-1.zip"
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
    foreach($kind in 'build','trail'){
        $d="$cold\$kind"
        Copy-Input $cold $d source
        Run-Image "$kind-make" $prep $d ([IO.File]::ReadAllText("$d\make.ints")) 0 $built.calls["$kind-make"].stdout
        Run-Image "$kind-build" $cc $d
        $log.images[$kind]=Get-Identity "$d\linked.exe"
        Confirm-Condition ($log.images[$kind] -ceq $built.images[$kind]) 'cold image'
        $case=if($kind -eq 'build'){'v03','unit12-r0-3'}else{'v04','trail6-3'}
        $prior=Get-Content "$repo\$($case[0])\result.json" -Raw|ConvertFrom-Json -AsHashtable
        Remember-World "$kind-before" $d
        Run-Image "$kind-demo" "$d\linked.exe" $d ([IO.File]::ReadAllText("$d\query.ints")) 0 $prior.calls[$case[1]].stdout
        Remember-World "$kind-after" $d
        Check-Set $log.states["$kind-before"] $log.states["$kind-after"] $kind
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
