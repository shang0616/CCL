param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Rebind $Run
try{
    $root="$homeDir\target\rebind"
    $dir="$out\bundle"
    foreach($p in 'station.exe','source','prep/a','prep/plan'){Copy-Input "$root\b01\seed" $dir $p}
    New-Folder "$dir\bin"
    foreach($p in 'add/000','recipe','make.ints'){Copy-Input "$root\b01\lab" "$dir\lab" $p}
    Copy-Input rebind $dir 使用说明.txt
    foreach($family in 'digits','sum'){
        $d="$dir\$family"
        Copy-Input rebind $d "$family.cclng" sample
        [IO.File]::WriteAllText("$d\generate.ints","740`n6`n")
        foreach($i in 0..23){
            $name='{0:d3}' -f $i
            Copy-Input "$root\v02\units\$family\$name" "$d\units\$name" a
            [IO.File]::WriteAllText("$d\units\$name\plan","0?1`n")
            Copy-Input "$root\v03\$family" "$d\binary" "item/$name"
            Copy-Input "$root\v04\$family" "$d\reply" "item/$name"
        }
        [IO.File]::WriteAllText("$d\binary\read.ints","741`n6`n")
        [IO.File]::WriteAllText("$d\reply\read.ints","742`n6`n")
    }
    $zip="$ev\CCL-Rebind-1.zip"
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
    Copy-Input $cold "$cold\lab" source
    $b=Get-Content "$repo\b01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Run-Image lab-make $prep "$cold\lab" ([IO.File]::ReadAllText("$cold\lab\make.ints")) 0 $b.calls['lab-make'].stdout
    Run-Image lab-build $cc "$cold\lab"
    $log.images.lab=Get-Identity "$cold\lab\linked.exe"
    Confirm-Condition ($log.images.lab -ceq $b.images.lab) 'cold actor'
    # Verify both sides of the first native witness using the compiler's
    # separate compare-only operation. No second scoring or child execution.
    $data=Get-Content "$repo\v03\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($family in 'digits','sum'){
        $wire=[int[]]$data.calls[$family].stdout.TrimEnd().Split("`n")
        Confirm-Condition ($wire[0] -eq 744 -and $wire[1] -eq 6 -and $wire[26] -eq 1) 'witness'
        foreach($idx in $wire[27..28]){
            Confirm-Condition ($idx -ge 0 -and $idx -lt 6) 'history'
            foreach($move in 0,1){
                $name='{0:d3}' -f (4*$idx+$move)
                $job="$cold\$family\units\$name"
                Copy-Input "$cold\$family\binary\item" $job $name linked.exe
                Run-Image "$family-$name" $cc $job
                Confirm-Condition ((Get-Identity "$job\linked.exe") -ceq $data.states[$family]["item/$name"]) 'witness identity'
            }
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
