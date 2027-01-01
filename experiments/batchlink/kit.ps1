param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-BatchLink $Run
try{
    $root="$homeDir\target\batchlink"
    $dir="$out\kit"
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\b01\seed" $dir $p}
    New-Folder "$dir\bin"
    foreach($kind in 'draft','check'){
        foreach($p in 'add/000','add/001','add/002','recipe','make.ints'){
            Copy-Input "$root\b01\$kind" "$dir\$kind" $p
        }
    }
    Copy-Input batchlink $dir 使用说明.txt
    $made=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $read=Get-Content "$repo\v03\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($key in $made.calls.Keys){
        foreach($p in 'order','reply'){Copy-Input "$root\v03\$key" "$dir\$key" $p}
        [IO.File]::WriteAllText("$dir\$key\draft.ints",$made.calls[$key].stdin)
        [IO.File]::WriteAllText("$dir\$key\check.ints",$read.calls[$key].stdin)
    }
    $zip="$ev\CCL-BatchLink-1.zip"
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
    $b=Get-Content "$repo\b01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $actors=@{}
    foreach($kind in 'draft','check'){
        $d="$cold\$kind"
        Copy-Input $cold $d source
        Run-Image "$kind-make" $prep $d ([IO.File]::ReadAllText("$d\make.ints")) 0 $b.calls["$kind-make"].stdout
        Run-Image "$kind-build" $cc $d
        $actors[$kind]="$d\linked.exe"
        $log.images[$kind]=Get-Identity $actors[$kind]
        Confirm-Condition ($log.images[$kind] -ceq $b.images[$kind]) 'cold image'
    }
    foreach($key in $made.calls.Keys){
        $d="$cold\$key"
        foreach($kind in 'draft','check'){
            $expected=if($kind -eq 'draft'){$made.calls[$key]}else{$read.calls[$key]}
            Run-Image "$key-$kind" $actors[$kind] $d ([IO.File]::ReadAllText("$d\$kind.ints")) 0 $expected.stdout
            $log.states["$key-$kind"]=Get-Inventory $d
            Confirm-Condition ((Get-Identity "$d\bundle") -ceq $read.states[$key].bundle) 'cold bundle'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
